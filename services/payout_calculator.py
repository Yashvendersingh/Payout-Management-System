class PayoutCalculator:
    ADVANCE_RATE = 0.10  # 10%

    @staticmethod
    def calculate_advance(earning: float) -> float:
        return round(earning * PayoutCalculator.ADVANCE_RATE, 2)

    @staticmethod
    def calculate_final_payout(earning: float, advance_paid: float) -> float:
        return round(earning - advance_paid, 2)

    @staticmethod
    def calculate_rejected_adjustment(advance_paid: float) -> float:
        return round(-advance_paid, 2)
