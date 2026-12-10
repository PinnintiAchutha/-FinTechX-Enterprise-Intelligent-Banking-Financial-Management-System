"""Keyword-based local merchant auto-categorizer for expenses."""
from apps.finance.models import ExpenseCategory

KEYWORD_MAP = {
    ExpenseCategory.GROCERIES: ("whole foods", "grocery", "mart", "supermarket", "fresh"),
    ExpenseCategory.DINING: ("cafe", "coffee", "bistro", "restaurant", "pizza", "burger"),
    ExpenseCategory.UTILITIES: ("fiber", "electric", "water", "internet", "utility", "cloud"),
    ExpenseCategory.TRANSPORT: ("uber", "lyft", "fuel", "gas", "metro", "transit"),
    ExpenseCategory.TRAVEL: ("airline", "hotel", "flight", "booking", "resort"),
    ExpenseCategory.HEALTHCARE: ("pharmacy", "clinic", "hospital", "dental", "med"),
    ExpenseCategory.ENTERTAINMENT: ("stream", "cinema", "music", "game", "theater"),
    ExpenseCategory.SHOPPING: ("store", "shop", "gear", "mall", "retail"),
}


def classify_merchant_category(merchant_name: str) -> str:
    """Predict normalized ExpenseCategory from merchant descriptor locally."""
    text = (merchant_name or "").lower()
    for category, keywords in KEYWORD_MAP.items():
        if any(kw in text for kw in keywords):
            return category
    return ExpenseCategory.OTHER
