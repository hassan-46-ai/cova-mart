"""Shared catalogue metadata + the compact JSON writer (used by build_catalog.py and server/load_data.py)."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "data" / "catalog.json"

UNIT_AR = {
    "kg": "كجم", "g": "جم", "L": "لتر", "ml": "مل", "pcs": "قطعة", "pc": "قطعة", "pack": "عبوة",
    "packs": "عبوة", "bags": "كيس", "sachets": "ظرف", "rolls": "لفة", "roll": "لفة", "m": "متر",
    "sheets": "منديل", "sticks": "عود", "bunch": "حزمة", "bunches": "حزم", "capsules": "كبسولة",
    "tablets": "قرص",
}

# id, nameEn, nameAr, subtitleEn, subtitleAr, tint, icon, descEn, descAr, storageEn, storageAr
CATEGORIES = [
    ("produce", "Fresh Produce", "خضار وفاكهة", "Picked fresh daily", "طازجة كل يوم", "D8F5E3", "produce",
     "{n}, selected daily and packed fresh for your table.", "{n} يتم اختياره يومياً ويصلك طازجاً لمائدتك.",
     "Keep refrigerated and rinse before eating.", "يُحفظ في الثلاجة ويُغسل قبل الاستخدام."),
    ("dairy", "Dairy & Eggs", "ألبان وبيض", "Chilled & creamy", "باردة وكريمية", "DCEBFF", "dairy",
     "{n}: a daily essential from the chilled aisle.", "{n} من أساسيات المطبخ اليومية، محفوظ بارداً.",
     "Store between 2°C and 6°C. Check the date on the pack.", "يُحفظ بين 2 و6 درجات مئوية. راجع تاريخ الصلاحية."),
    ("bakery", "Bakery", "مخبوزات", "Oven fresh", "طازجة من الفرن", "FFE8CF", "bakery",
     "{n}, baked fresh and best enjoyed the same day.", "{n} مخبوز طازجاً ويُفضّل تناوله في نفس اليوم.",
     "Keep in a cool, dry place and eat within 2 days.", "يُحفظ في مكان بارد وجاف ويُستهلك خلال يومين."),
    ("coffee", "Coffee & Tea", "قهوة وشاي", "From the Cova coffee bar", "من ركن قهوة كوفا", "E9DFD3", "coffee",
     "{n}, chosen to bring the Cova coffee bar experience home.", "{n} مختار ليمنحك تجربة ركن قهوة كوفا في بيتك.",
     "Seal tightly and keep away from light and moisture.", "يُغلق جيداً ويُحفظ بعيداً عن الضوء والرطوبة."),
    ("drinks", "Beverages", "مشروبات", "Cold & refreshing", "باردة ومنعشة", "D5F6F5", "drinks",
     "{n}, served best chilled.", "{n} الأفضل عند تقديمه بارداً.",
     "Serve chilled. Refrigerate after opening.", "يُقدّم بارداً ويُحفظ في الثلاجة بعد الفتح."),
    ("snacks", "Snacks & Sweets", "سناكس وحلويات", "Treat yourself", "دلّع نفسك", "FFE1E6", "snacks",
     "{n}, a small treat for any time of day.", "{n} مكافأة صغيرة في أي وقت من اليوم.",
     "Store in a cool, dry place.", "يُحفظ في مكان بارد وجاف."),
    ("pantry", "Pantry", "بقالة", "Kitchen staples", "أساسيات المطبخ", "F2EBD0", "pantry",
     "{n}, a dependable kitchen staple.", "{n} من أساسيات المطبخ.",
     "Store in a cool, dry place away from sunlight.", "يُحفظ في مكان بارد وجاف بعيداً عن الشمس."),
    ("frozen", "Frozen", "مجمدات", "Ready when you are", "جاهزة وقت ما تحب", "E0E7FF", "frozen",
     "{n}, frozen at its best so dinner is never far away.", "{n} مجمّد في أفضل حالاته ليكون العشاء جاهزاً دائماً.",
     "Keep frozen at -18°C. Do not refreeze after thawing.", "يُحفظ مجمداً عند -18 درجة. لا يُعاد تجميده بعد الإذابة."),
    ("care", "Personal Care", "عناية شخصية", "Everyday essentials", "احتياجاتك اليومية", "F3E3FF", "care",
     "{n} for your everyday routine.", "{n} لروتينك اليومي.",
     "Store at room temperature, away from direct heat.", "يُحفظ في درجة حرارة الغرفة بعيداً عن الحرارة المباشرة."),
    ("home", "Home & Cleaning", "منزل ومنظفات", "Keep it spotless", "بيت نظيف ولامع", "E4F1F4", "home",
     "{n}, a practical pick to keep the home fresh and tidy.", "{n} اختيار عملي ليبقى بيتك نظيفاً ومنعشاً.",
     "Keep out of reach of children. Store in a dry place.", "يُحفظ بعيداً عن متناول الأطفال وفي مكان جاف."),
]

# category -> [(sub id, English, Arabic)]
SUBS = {
    "produce": [("fruit", "Fruits", "فواكه"), ("veg", "Vegetables", "خضروات"), ("herbs", "Fresh Herbs", "أعشاب طازجة"), ("dried", "Dates & Dried Fruit", "تمور وفاكهة مجففة")],
    "dairy": [("milk", "Milk", "حليب"), ("yogurt", "Yogurt & Laban", "زبادي ولبن"), ("cheese", "Cheese", "جبن"), ("butter", "Butter & Cream", "زبدة وقشطة"), ("eggs", "Eggs", "بيض"), ("dessert", "Dairy Desserts", "حلويات ألبان")],
    "bakery": [("bread", "Bread", "عيش"), ("toast", "Toast & Buns", "توست وعيش برجر"), ("pastry", "Pastries", "معجنات"), ("cake", "Cakes & Sweets", "كيك وحلويات"), ("rusk", "Rusk & Kaak", "بقسماط وكعك")],
    "coffee": [("coffee", "Coffee", "قهوة"), ("tea", "Tea", "شاي"), ("herbal", "Herbal & Hot Drinks", "أعشاب ومشروبات ساخنة"), ("syrup", "Syrups & Creamers", "سيرب ومبيضات")],
    "drinks": [("water", "Water", "مياه"), ("soda", "Soft Drinks", "مشروبات غازية"), ("juice", "Juices", "عصائر"), ("energy", "Energy & Sports", "طاقة ورياضة"), ("cold", "Iced Tea & Malt", "آيس تي وشعير")],
    "snacks": [("chips", "Chips & Crisps", "شيبسي وسناكس"), ("nuts", "Nuts & Seeds", "مكسرات وسوداني"), ("choc", "Chocolate", "شوكولاتة"), ("biscuit", "Biscuits & Cookies", "بسكويت وكوكيز"), ("candy", "Candy & Gum", "حلوى ولبان")],
    "pantry": [("rice", "Rice & Grains", "أرز وحبوب"), ("pasta", "Pasta & Noodles", "مكرونة ونودلز"), ("oil", "Oil & Sugar", "زيوت وسكر"), ("canned", "Canned Food", "معلبات"), ("spices", "Spices", "بهارات"), ("sauces", "Sauces", "صلصات"), ("spreads", "Jam, Honey & Cereal", "مربى وعسل وسيريال")],
    "frozen": [("veg", "Frozen Vegetables", "خضروات مجمدة"), ("meat", "Meat & Poultry", "لحوم ودواجن"), ("seafood", "Seafood", "مأكولات بحرية"), ("ready", "Ready Meals", "وجبات جاهزة"), ("ice", "Ice Cream", "آيس كريم")],
    "care": [("hair", "Hair Care", "العناية بالشعر"), ("body", "Body & Bath", "استحمام وجسم"), ("oral", "Oral Care", "العناية بالفم"), ("skin", "Skin & Sun", "بشرة وشمس"), ("deo", "Deodorants", "مزيلات عرق"), ("hygiene", "Hygiene & Baby", "نظافة وأطفال")],
    "home": [("laundry", "Laundry", "غسيل"), ("dish", "Dishwashing", "أطباق"), ("clean", "Cleaners", "منظفات"), ("paper", "Paper & Foil", "ورقيات وألومنيوم"), ("air", "Air & Insects", "معطرات ومبيدات"), ("misc", "Batteries & Party", "بطاريات وحفلات")],
}


def h(text: str) -> int:
    return int(hashlib.md5(text.encode()).hexdigest(), 16)


def money_round(v: float) -> float:
    if v < 20:
        return round(v * 2) / 2
    if v < 200:
        return float(round(v))
    return float(round(v / 5) * 5)


def write_catalog(rows):
    """rows: dicts with id, cat, sub, en, ar, price, old (0/None), unit, rating (3.0-5.0), reviews, stock (bool)."""
    cats = []
    for cid, en, ar, sen, sar, tint, icon, den, dar, stren, strar in CATEGORIES:
        cats.append({"id": cid, "nameEn": en, "nameAr": ar, "subtitleEn": sen, "subtitleAr": sar, "tint": tint,
                     "icon": icon, "descEn": den, "descAr": dar, "storageEn": stren, "storageAr": strar,
                     "subs": [{"id": i, "en": e, "ar": a} for i, e, a in SUBS[cid]]})
    products = [[r["id"], r["cat"], r["sub"], r["en"], r["ar"], r["price"], r.get("old") or 0, r["unit"],
                 int(round(r["rating"] * 10)), int(r["reviews"]), 1 if r.get("stock", True) else 0] for r in rows]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    (OUT.parent / "categories.json").write_text(json.dumps({"categories": cats}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    OUT.write_text(json.dumps({"v": 2, "categories": cats, "products": products}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    kb = OUT.stat().st_size / 1024
    print(f"{len(products)} products, {len(cats)} categories -> {OUT} ({kb:.0f} KB)")
