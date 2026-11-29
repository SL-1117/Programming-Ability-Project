/*
 * NUC140 4-Digit Electronic Lock - register-level LCD / keypad / 7-segment
 *
 * Keypad map from BSP Scankey.c:
 *   PA2 low -> keys 1,4,7
 *   PA1 low -> keys 2,5,8
 *   PA0 low -> keys 3,6,9
 * Therefore: P = 7, L = 9, key 8 unused.
 *
 * LCD protocol is adapted from the course/BSP LCD.c transaction format,
 * but implemented here directly through SPI3 registers. No LCD.c/LCD.h,
 * ScanKey(), OpenKeyPad(), Seven_Segment.c, or ShowSevenSegment() calls.
 *
 * Required project include paths:
 *   NUC100Series.h (device register definitions)
 *   Font5x7.h (font data only; copy from BSP Library/Nu-LB-NUC140/Include)
 *
 * This file assumes reset-default HIRC/HCLK clock (~22.1184 MHz).
 * If your startup code changes HCLK, adjust SPI3_DIVIDER accordingly.
 */

 ```c

#include <stdint.h>
#include <string.h>
#include "NUC100Series.h"
#include "Font5x7.h"

#define KEY_NONE 0u
#define KEY_PEEK 7u
#define KEY_LOCK 9u
#define INPUT_MAX 4u

#define SPI3_DIVIDER 21u   /* HCLK/(21+1) ~= 1 MHz at 22.1184 MHz */

typedef enum { UNLOCKED = 0, LOCKED = 1 } LOCK_STATE;

static LOCK_STATE lock_state = UNLOCKED;
static char saved_password[5] = {0};
static char typed[INPUT_MAX + 1] = {0};
static uint8_t typed_len = 0;
static uint8_t key_candidate = 0, key_stable_count = 0, key_latched = 0;
static uint8_t seg_digits[4] = {0,0,0,0};

static const uint8_t seg_code[10] = {
    0x82, 0xEE, 0x07, 0x46, 0x6A,
    0x52, 0x12, 0xE6, 0x02, 0x62
};

/* ---------- minimal delay ---------- */
static void delay_us(uint32_t us)
{
    /* Approximate loop delay for HCLK around 22 MHz; tune if needed. */
    volatile uint32_t i;
    while (us--) for (i = 0; i < 5; ++i) __NOP();
}

/* ---------- protected register access and SPI3 pin mux ---------- */
static void unlock_regs(void)
{
    SYS->REGWRPROT = 0x59;
    SYS->REGWRPROT = 0x16;
    SYS->REGWRPROT = 0x88;
}

static void lock_regs(void)
{
    SYS->REGWRPROT = 0;
}

static void spi3_init_direct(void)
{
    unlock_regs();

    /* SPI3 clock enable; SPI3 clock source = HCLK. */
    CLK->APBCLK |= CLK_APBCLK_SPI3_EN_Msk;
    CLK->CLKSEL1 &= ~CLK_CLKSEL1_SPI3_S_Msk;

    /* GPD8=SPI3_SS0, GPD9=SPI3_CLK, GPD10=MISO0, GPD11=MOSI0. */
    SYS->GPD_MFP = (SYS->GPD_MFP & ~(BIT8|BIT9|BIT10|BIT11)) |
                   (BIT8|BIT9|BIT10|BIT11);

    lock_regs();

    /* Master, mode 0, 9-bit frame; manual active-low SS0. */
    SPI3->CNTRL = (9u << SPI_CNTRL_TX_BIT_LEN_Pos) | SPI_CNTRL_TX_NEG_Msk;
    SPI3->CNTRL2 |= SPI_CNTRL2_BCn_Msk;
    SPI3->DIVIDER = SPI3_DIVIDER;
    SPI3->SSR = 0;
}

/* One 9-bit UC1601 transaction. D/C=0 command, D/C=1 data. */
static void lcd_spi_write(uint16_t value)
{
    SPI3->SSR = (SPI3->SSR & ~(SPI_SSR_AUTOSS_Msk |
                              SPI_SSR_SS_LVL_Msk |
                              SPI_SSR_SSR_Msk)) | SPI_SS0;
    SPI3->TX[0] = value;
    SPI3->CNTRL |= SPI_CNTRL_GO_BUSY_Msk;
    while (SPI3->CNTRL & SPI_CNTRL_GO_BUSY_Msk) { }
    /* Drain received word to prevent RX FIFO accumulation. */
    (void)SPI3->RX[0];
    SPI3->SSR &= ~(SPI_SSR_AUTOSS_Msk | SPI_SSR_SS_LVL_Msk | SPI_SS0);
}

static void lcd_command(uint8_t cmd) { lcd_spi_write(cmd); }
static void lcd_data(uint8_t data)   { lcd_spi_write(0x100u | data); }

static void lcd_set_address(uint8_t page, uint8_t col)
{
    lcd_command((uint8_t)(0xB0u | (page & 0x0Fu)));
    lcd_command((uint8_t)(0x10u | ((col >> 4) & 0x0Fu)));
    lcd_command((uint8_t)(col & 0x0Fu));
}

static void lcd_init_direct(void)
{
    spi3_init_direct();
    delay_us(5000);
    lcd_command(0xEB); /* bias */
    lcd_command(0x81); /* set Vbias potentiometer command */
    lcd_command(0xA0); /* set RAM address control */
    lcd_command(0xC0); /* set COM scan direction */
    lcd_command(0xAF); /* display enable */
    delay_us(5000);
}

static void lcd_clear_direct(void)
{
    uint8_t page, x;
    for (page = 0; page < 8; ++page) {
        lcd_set_address(page, 0);
        for (x = 0; x < 132; ++x) lcd_data(0x00);
    }
}

/* 5x7 ASCII font. 4 rows × 16 chars, 8-pixel cell spacing. */
static void lcd_put_char(uint8_t x, uint8_t y, char ch)
{
    uint8_t i, index;
    if (ch < 0x20 || ch > 0x7F) ch = ' ';
    index = (uint8_t)(ch - 0x20);

    /* Course LCD driver writes columns in reverse order with +1 offset. */
    for (i = 0; i < 8; ++i) {
        uint8_t v = (i < 5) ? Font5x7[index * 5u + i] : 0x00;
        lcd_set_address((uint8_t)(y / 8u), (uint8_t)(129u - x - i));
        lcd_data(v);
    }
}

static void lcd_put_line(uint8_t line, const char *s)
{
    uint8_t col;
    for (col = 0; col < 16; ++col) {
        char ch = (s && s[col]) ? s[col] : ' ';
        lcd_put_char((uint8_t)(col * 8u), (uint8_t)(line * 16u), ch);
    }
}

static void lcd_refresh(const char *message)
{
    char row0[17] = "                ";
    char row1[17] = "                ";
    char row3[17] = "                ";
    uint8_t i;

    if (lock_state == LOCKED) memcpy(row0, "Lock", 4);
    else memcpy(row0, "Unlock", 6);

    memcpy(row1, "Password:", 9);
    for (i = 0; i < typed_len && (9u + i) < 16u; ++i) row1[9u+i] = '*';
    if (message) {
        for (i = 0; i < 16 && message[i]; ++i) row3[i] = message[i];
    }

    lcd_put_line(0, row0);
    lcd_put_line(1, row1);
    lcd_put_line(3, row3);
}

/* ---------- keypad: direct GPIO, mapping follows BSP Scankey.c ---------- */
static void keypad_init_direct(void)
{
    /* PA0..PA5 quasi-bidirectional, exactly as BSP OpenKeyPad configures. */
    PA->PMD &= ~0x00000FFFu;
    PA->PMD |=  0x00000FFFu; /* PMD=11 for PA0..PA5 */
    PA->DOUT |= (BIT0|BIT1|BIT2|BIT3|BIT4|BIT5);
}

static uint8_t keypad_scan_raw(void)
{
    PA->DOUT = (PA->DOUT & ~(BIT0|BIT1|BIT2|BIT3|BIT4|BIT5)) |
                  (BIT0|BIT1|BIT2|BIT3|BIT4|BIT5);
    PA->DOUT &= ~BIT2;
    delay_us(50);
    if (!(PA->PIN & BIT3)) return 1;
    if (!(PA->PIN & BIT4)) return 4;
    if (!(PA->PIN & BIT5)) return 7;

    PA->DOUT |= BIT2;
    PA->DOUT &= ~BIT1;
    delay_us(50);
    if (!(PA->PIN & BIT3)) return 2;
    if (!(PA->PIN & BIT4)) return 5;
    if (!(PA->PIN & BIT5)) return 8;

    PA->DOUT |= BIT1;
    PA->DOUT &= ~BIT0;
    delay_us(50);
    if (!(PA->PIN & BIT3)) return 3;
    if (!(PA->PIN & BIT4)) return 6;
    if (!(PA->PIN & BIT5)) return 9;

    PA->DOUT |= (BIT0|BIT1|BIT2);
    return KEY_NONE;
}

static uint8_t keypad_debounce_event(uint8_t raw)
{
    /* Non-blocking debounce: the display keeps refreshing while a key is held. */
    if (raw == KEY_NONE) {
        key_candidate = KEY_NONE;
        key_stable_count = 0;
        key_latched = 0;
        return KEY_NONE;
    }

    if (raw != key_candidate) {
        key_candidate = raw;
        key_stable_count = 1;
        return KEY_NONE;
    }

    if (key_stable_count < 20u) ++key_stable_count;
    if (key_stable_count >= 8u && !key_latched) {
        key_latched = 1;
        return raw;
    }
    return KEY_NONE;
}

/* ---------- 7-segment: direct GPIO ---------- */
static void seg_init_direct(void)
{
    /* PC4..PC7 output; PE0..PE7 quasi-bidirectional, matching BSP setup. */
    PC->PMD = (PC->PMD & ~(0xFFu << 8)) | (0x55u << 8);
    PE->PMD = (PE->PMD & ~0xFFFFu) | 0xFFFFu;
    PC->DOUT &= ~(BIT4|BIT5|BIT6|BIT7);
    PE->DOUT &= ~0xFFu;
}

static void seg_set_from_input(void)
{
    uint8_t i;
    uint8_t n = (typed_len > 4u) ? 4u : typed_len;
    uint8_t start = (typed_len > 4u) ? (uint8_t)(typed_len - 4u) : 0u;

    /* Physical scan order is left-to-right (seg_digits[0] is leftmost).
       New digits enter from the right; earlier digits are pushed left.
       Example: 1 -> 0001, 12 -> 0012, 123 -> 0123, 1234 -> 1234. */
    for (i = 0; i < 4u; ++i)
        seg_digits[i] = 0u;

    for (i = 0; i < n; ++i)
        seg_digits[4u - n + i] = (uint8_t)(typed[start + i] - '0');
}

static void seg_show_0000(void);

static void seg_set_from_saved_password(void)
{
    uint8_t i;

    if (saved_password[0] == '\0') {
        seg_show_0000();
        return;
    }

    /* Saved password is displayed in normal left-to-right order. */
    for (i = 0; i < 4u; ++i)
        seg_digits[i] = (uint8_t)(saved_password[i] - '0');
}

static void seg_show_0000(void)
{
    seg_digits[0]=seg_digits[1]=seg_digits[2]=seg_digits[3]=0;
}

static void seg_scan_once(void)
{
    uint8_t i, bit;
    uint8_t digit_pin;
    for (i = 0; i < 4; ++i) {
        /* Physical digit-select wiring is opposite to the logical order:
           PC7 is the leftmost digit and PC4 is the rightmost digit.
           Keep seg_digits[0] as the leftmost character and scan PC7 -> PC4. */
        digit_pin = (uint8_t)(7u - i);

        /* Turn all digit commons off before changing segment data. */
        PC->DOUT &= ~(BIT4|BIT5|BIT6|BIT7);

        for (bit = 0; bit < 8; ++bit) {
            if (seg_code[seg_digits[i]] & (1u << bit))
                PE->DOUT |= (1u << bit);
            else
                PE->DOUT &= ~(1u << bit);
        }

        PC->DOUT |= (1u << digit_pin);
        delay_us(700);
        PC->DOUT &= ~(1u << digit_pin);
    }
}

/* ---------- application ---------- */
static void clear_entry(const char *msg)
{
    typed_len = 0;
    typed[0] = '\0';
    seg_show_0000();
    lcd_refresh(msg);
}

static uint8_t valid_setup_password(void)
{
    uint8_t i;
    if (typed_len != 4u) return 0;
    for (i = 0; i < 4; ++i)
        if (typed[i] < '1' || typed[i] > '6') return 0;
    return 1;
}

static uint8_t password_correct(void)
{
    return (typed_len == 4u && strcmp(typed, saved_password) == 0);
}

static void add_number(uint8_t k)
{
    if (k < 1u || k > 6u) return;
    /* Both setup and unlock attempts accept exactly four digits maximum. */
    if (typed_len >= 4u || typed_len >= INPUT_MAX) return;

    typed[typed_len++] = (char)('0' + k);
    typed[typed_len] = '\0';
    if (lock_state == UNLOCKED) seg_set_from_input();
    else seg_show_0000();
    lcd_refresh("");
}

static void process_lock_key(void)
{
    if (lock_state == UNLOCKED) {
        if (valid_setup_password()) {
            memcpy(saved_password, typed, 5);
            lock_state = LOCKED;
            clear_entry("Locked");
        } else {
            clear_entry("Bad password!");
        }
    } else {
        if (password_correct()) {
            lock_state = UNLOCKED;
            saved_password[0] = '\0';
            clear_entry("Unlocked");
        } else {
            clear_entry("Access denied!");
        }
    }
}

int main(void)
{
    uint8_t raw, event, was_peeking = 0;

    keypad_init_direct();
    seg_init_direct();
    lcd_init_direct();
    lcd_clear_direct();
    seg_show_0000();
    lcd_refresh("Ready");

    while (1) {
        /* Refresh multiplexed display on every pass; never block for key release. */
        seg_scan_once();

        raw = keypad_scan_raw();

        /* P=7 is a hold-to-peek key, not a normal one-shot key event. */
        if (raw == KEY_PEEK) {
            if (lock_state == LOCKED) seg_set_from_saved_password();
            else seg_show_0000();
            was_peeking = 1;
        } else if (was_peeking) {
            was_peeking = 0;
            if (lock_state == LOCKED) seg_show_0000();
            else seg_set_from_input();
        }

        event = keypad_debounce_event(raw);
        if (event >= 1u && event <= 6u) {
            add_number(event);
        } else if (event == KEY_LOCK) {
            process_lock_key();
        }
        /* 8 has no function. P is handled continuously above. */
        delay_us(1000);
    }
}
