import time

def main():
    t0 = time.perf_counter()
    st = 777123
    flagged = 0
    paise_sum = 0
    for _ in range(1000000):
        st = (st * 1103515245 + 12345) & 2147483647
        amt_paise = 100 + (st % 5000000)
        velocity = (st >> 8) & 31
        merchant_risk = (st >> 13) & 15
        score = 0
        if amt_paise > 2500000: score += 40
        if velocity > 20: score += 35
        if merchant_risk >= 12: score += 30
        if score >= 70: flagged += 1
        paise_sum = (paise_sum + amt_paise) & 2147483647
    us = int((time.perf_counter() - t0) * 1_000_000)
    print(f"Python 3 UPI Risk Engine (1M txns) | Flagged={flagged} | PaiseHash={paise_sum} | Time_us={us}")

if __name__ == "__main__":
    main()
