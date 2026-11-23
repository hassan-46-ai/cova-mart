#!/usr/bin/env python3
"""Generates the small bundled DEMO catalogue -> assets/data/catalog.json (+ categories.json)

These are GENERIC products (no brand names) expanded from product families x types x pack sizes.
Names, sizes and prices are realistic placeholders - NOT a real price list. For your real
range use server/load_data.py with your own CSV.

    python3 tools/build_catalog.py        # 400 demo products (default)
    python3 tools/build_catalog.py 5000   # bigger demo
"""
from collections import Counter
from catalog_meta import h, money_round, write_catalog, UNIT_AR  # noqa: F401
import re

FAMILIES = []


def V(s):
    return [tuple(x.strip().split("|")) for x in s.split(",")] if s else [("", "")]


def Z(s):
    out = []
    for x in s.split(","):
        unit, mult = x.rsplit(":", 1)
        out.append((unit.strip(), float(mult)))
    return out


_SUB_TO_CAT = {**{k: "pantry" for k in ("rice", "pasta", "oil", "canned", "spices", "sauces", "spreads")},
               **{k: "care" for k in ("hair", "body", "oral", "skin", "deo", "hygiene")},
               **{k: "home" for k in ("laundry", "dish", "clean", "paper", "air", "misc")}}


def F(cat, sub, base, en, ar, variants, sizes):
    cat = _SUB_TO_CAT.get(cat, cat)  # pantry/care/home families are written with their sub id first
    FAMILIES.append((cat, sub, base, en, ar, V(variants), Z(sizes)))


KG3 = "500 g:.55,1 kg:1,2 kg:1.9"
FRUIT_FL = "Strawberry|فراولة,Mango|مانجو,Banana|موز,Peach|خوخ,Apple|تفاح,Orange|برتقال,Pineapple|أناناس,Guava|جوافة,Blueberry|توت أزرق,Raspberry|توت أحمر,Cherry|كرز,Lemon|ليمون,Coconut|جوز الهند,Vanilla|فانيليا,Chocolate|شوكولاتة"

# ------------------------------------------------------------------ PRODUCE
for en, ar, p in [("Bananas", "موز", 38), ("Red Apples", "تفاح أحمر", 75), ("Green Apples", "تفاح أخضر", 80), ("Oranges", "برتقال", 28), ("Mandarins", "يوسفي", 35), ("Lemons", "ليمون", 45), ("Limes", "ليمون أخضر", 90), ("Green Grapes", "عنب أخضر", 80), ("Red Grapes", "عنب أحمر", 85), ("Black Grapes", "عنب أسود", 90), ("Strawberries", "فراولة", 60), ("Watermelon", "بطيخ", 18), ("Melon", "شمام", 30), ("Mango", "مانجو", 70), ("Guava", "جوافة", 40), ("Pomegranate", "رمان", 60), ("Figs", "تين", 90), ("Peaches", "خوخ", 65), ("Plums", "برقوق", 70), ("Pears", "كمثرى", 70), ("Pineapple", "أناناس", 55), ("Kiwi", "كيوي", 150), ("Avocado", "أفوكادو", 190), ("Cherries", "كرز", 250), ("Blueberries", "توت أزرق", 400), ("Raspberries", "توت", 380), ("Papaya", "بابايا", 80), ("Apricots", "مشمش", 70), ("Fresh Dates", "بلح طازج", 60), ("Prickly Pear", "تين شوكي", 40), ("Cantaloupe", "كانتالوب", 35), ("Persimmon", "كاكا", 70), ("Grapefruit", "جريب فروت", 40), ("Nectarines", "نكتارين", 80), ("Quince", "سفرجل", 60), ("Coconut", "جوز هند", 100), ("Dragon Fruit", "فاكهة التنين", 220)]:
    F("produce", "fruit", p, "{v} " + en, ar + " {v}", "Egyptian|مصري,Imported|مستورد", KG3)

for en, ar, p in [("Tomatoes", "طماطم", 22), ("Cherry Tomatoes", "طماطم كرزية", 90), ("Cucumbers", "خيار", 20), ("Potatoes", "بطاطس", 25), ("Sweet Potatoes", "بطاطا", 30), ("Red Onions", "بصل أحمر", 18), ("White Onions", "بصل أبيض", 18), ("Spring Onions", "بصل أخضر", 25), ("Carrots", "جزر", 20), ("Green Peppers", "فلفل أخضر", 35), ("Red Peppers", "فلفل أحمر", 60), ("Yellow Peppers", "فلفل أصفر", 65), ("Hot Peppers", "فلفل حار", 40), ("Lettuce", "خس", 18), ("Iceberg Lettuce", "خس أيسبرج", 30), ("Cabbage", "كرنب", 15), ("Red Cabbage", "كرنب أحمر", 22), ("Cauliflower", "قرنبيط", 25), ("Broccoli", "بروكلي", 70), ("Zucchini", "كوسة", 30), ("Eggplant", "باذنجان", 22), ("Spinach", "سبانخ", 30), ("Molokhia", "ملوخية", 25), ("Okra", "بامية", 60), ("Garlic", "ثوم", 70), ("Ginger", "زنجبيل", 120), ("Mushrooms", "مشروم", 120), ("Corn", "ذرة", 15), ("Beetroot", "بنجر", 20), ("Radish", "فجل", 15), ("Leek", "كرات", 30), ("Celery", "كرفس", 30), ("Green Beans", "فاصوليا خضراء", 50), ("Peas", "بسلة", 40), ("Pumpkin", "قرع", 20), ("Fennel", "شمر", 30), ("Artichoke", "خرشوف", 60), ("Turnip", "لفت", 15), ("Rocket", "جرجير", 20), ("Taro (Colocasia)", "قلقاس", 35)]:
    F("produce", "veg", p, "{v} " + en, ar + " {v}", "Egyptian|مصري,Organic|عضوي", KG3)

for en, ar, p in [("Parsley", "بقدونس", 8), ("Dill", "شبت", 8), ("Coriander", "كزبرة", 8), ("Mint", "نعناع", 8), ("Basil", "ريحان", 15), ("Thyme", "زعتر أخضر", 15), ("Rosemary", "روزماري", 18), ("Sage", "مريمية", 18), ("Lemongrass", "ليمون جراس", 20), ("Chives", "ثوم معمر", 12), ("Oregano", "أوريجانو", 15), ("Tarragon", "طرخون", 20)]:
    F("produce", "herbs", p, "{v} " + en, ar + " {v}", "Fresh|طازج,Organic|عضوي", "1 bunch:1,3 bunches:2.7")

F("produce", "dried", 180, "{v} Dates", "تمر {v}", "Medjool|مجدول,Siwi|سيوي,Ajwa|عجوة,Sukkari|سكري,Khalas|خلاص,Barhi|برحي,Amri|عمري,Safawi|صفاوي", "250 g:.5,500 g:1,1 kg:1.9")
for en, ar, p in [("Raisins", "زبيب", 90), ("Dried Apricots", "مشمش مجفف", 110), ("Dried Figs", "تين مجفف", 140), ("Prunes", "برقوق مجفف", 130), ("Dried Cranberries", "توت بري مجفف", 200), ("Banana Chips", "شرائح موز", 100), ("Dried Mango", "مانجو مجففة", 220), ("Goji Berries", "جوجي", 350), ("Dried Apple", "تفاح مجفف", 150), ("Coconut Flakes", "جوز هند مبشور", 90), ("Mixed Dried Fruit", "فواكه مجففة مشكلة", 130), ("Dried Dates Paste", "عجوة تمر", 80)]:
    F("produce", "dried", p, en, ar, "", "200 g:.5,500 g:1.2,1 kg:2.2")

# ------------------------------------------------------------------ DAIRY
F("dairy", "milk", 42, "{v} Milk", "حليب {v}", "Full Cream|كامل الدسم,Low Fat|قليل الدسم,Skimmed|خالي الدسم,Lactose-Free|خالي من اللاكتوز,Long Life|طويل الأجل,Organic|عضوي,Calcium Enriched|غني بالكالسيوم", "200 ml:.25,500 ml:.55,1 L:1,1.5 L:1.45,2 L:1.9")
F("dairy", "milk", 30, "{v} Flavoured Milk", "حليب بنكهة {v}", "Chocolate|الشوكولاتة,Strawberry|الفراولة,Banana|الموز,Vanilla|الفانيليا,Mango|المانجو,Coffee|القهوة,Caramel|الكراميل,Hazelnut|البندق", "200 ml:.5,500 ml:1.1,1 L:1.9")
F("dairy", "milk", 75, "{v} Drink", "مشروب {v}", "Almond|اللوز,Oat|الشوفان,Soy|الصويا,Coconut|جوز الهند,Rice|الأرز,Hazelnut|البندق", "200 ml:.4,1 L:1")
F("dairy", "yogurt", 22, "{v} Yogurt", "زبادي {v}", "Natural|طبيعي,Low Fat Natural|طبيعي قليل الدسم,Greek|يوناني,Creamy Greek|يوناني كريمي," + FRUIT_FL, "170 g:.5,500 g:1.2,1 kg:2.1")
F("dairy", "yogurt", 18, "{v} Drinking Yogurt", "زبادي للشرب {v}", "Plain|سادة,Strawberry|فراولة,Mango|مانجو,Peach|خوخ,Blueberry|توت أزرق,Banana|موز,Vanilla|فانيليا,Pomegranate|رمان", "250 ml:.5,1 L:1.6")
F("dairy", "yogurt", 32, "{v} Labneh", "لبنة {v}", "Plain|سادة,Light|لايت,With Olives|بالزيتون,With Herbs|بالأعشاب,With Garlic|بالثوم,With Mint|بالنعناع", "200 g:.55,400 g:1,1 kg:2.2")
F("dairy", "yogurt", 24, "Laban {v}", "لبن {v}", "Rayeb|رايب,Zeer|زير,Ayran|عيران,Light|لايت,Buttermilk|مخيض", "200 ml:.4,500 ml:1,1 L:1.8,2 L:3.3")
F("dairy", "cheese", 60, "{v} Cheese", "جبنة {v}", "Domiati|دمياطي,Feta|فيتا,Roumi|رومي,Halloumi|حلومي,Mozzarella|موزاريلا,Cheddar|شيدر,Edam|إيدام,Gouda|جودة,Emmental|إيمنتال,Parmesan|بارميزان,Cottage|قريش,Ricotta|ريكوتا,Mascarpone|ماسكاربوني,Brie|بري,Camembert|كممبير,Blue|زرقاء,Labneh Balls|كرات اللبنة,Smoked|مدخنة,Processed|مطبوخة,Areesh|عريش", "150 g:.6,250 g:1,500 g:1.9")
F("dairy", "cheese", 55, "{v} Cheese Slices", "شرائح جبنة {v}", "Cheddar|شيدر,Emmental|إيمنتال,Mozzarella|موزاريلا,Edam|إيدام,Gouda|جودة,Light|لايت,Mixed|مشكلة,Smoked|مدخنة", "200 g:1,400 g:1.9")
F("dairy", "cheese", 45, "Cream Cheese {v}", "جبنة كريمي {v}", "Plain|سادة,Light|لايت,Garlic & Herbs|بالثوم والأعشاب,Chives|بالكرات,Strawberry|بالفراولة,Olives|بالزيتون,Pepper|بالفلفل,Smoked Salmon|بالسلمون", "150 g:.6,200 g:.8,400 g:1.5")
F("dairy", "cheese", 30, "Cheese Triangles {v}", "جبنة مثلثات {v}", "Original|أصلي,Light|لايت,Cheddar|شيدر,Cream|كريمي,Herbs|بالأعشاب,Spicy|حار,Pizza|بيتزا", "8 pcs:.6,16 pcs:1,24 pcs:1.4")
F("dairy", "cheese", 85, "Shredded {v} Cheese", "جبنة {v} مبشورة", "Mozzarella|موزاريلا,Cheddar|شيدر,Pizza Mix|بيتزا ميكس,Three Cheese|ثلاث أجبان,Parmesan|بارميزان", "200 g:.5,500 g:1.1,1 kg:2")
F("dairy", "butter", 38, "{v} Butter", "زبدة {v}", "Salted|مملحة,Unsalted|غير مملحة,Light|لايت,Organic|عضوية,Garlic Herb|بالثوم والأعشاب,Whipped|مخفوقة", "100 g:.5,200 g:1,500 g:2.3")
F("dairy", "butter", 130, "{v} Ghee", "سمنة {v}", "Cow|بقري,Buffalo|جاموسي,Vegetable|نباتي,Clarified|مصفاة,Organic|عضوية", "250 g:.5,500 g:1,1 kg:1.9,2 kg:3.6")
F("dairy", "butter", 32, "{v} Cream", "كريمة {v}", "Cooking|طبخ,Whipping|خفق,Sour|حامضة,Fresh|طازجة,Double|دبل,Light Cooking|طبخ لايت,Chantilly|شانتيه", "100 ml:.5,200 ml:1,500 ml:2.2")
F("dairy", "butter", 28, "{v} Qishta", "قشطة {v}", "Fresh|بلدي,Cow|بقري,Buffalo|جاموسي,Light|لايت", "150 g:.6,250 g:1,500 g:1.9")
F("dairy", "eggs", 60, "{v} Eggs", "بيض {v}", "White|أبيض,Brown|بلدي,Organic|عضوي,Omega-3|أوميجا 3,Free Range|حر الحركة,Quail|سمان", "6 pcs:.55,10 pcs:.85,12 pcs:1,30 pcs:2.4")
F("dairy", "dessert", 16, "{v}", "{v}", "Rice Pudding|أرز بلبن,Custard|مهلبية,Mouhalabia|مهلبية بالمكسرات,Cream Caramel|كريم كراميل,Chocolate Mousse|موس شوكولاتة,Panna Cotta|بانا كوتا,Tiramisu Cup|تيراميسو,Cheesecake Cup|تشيز كيك,Vanilla Pudding|بودينج فانيليا,Chocolate Pudding|بودينج شوكولاتة,Strawberry Pudding|بودينج فراولة,Umm Ali|أم علي", "100 g:.7,150 g:1,4 pcs:3.5")

# ------------------------------------------------------------------ BAKERY
F("bakery", "bread", 10, "{v} Bread", "عيش {v}", "Baladi|بلدي,Fino|فينو,Pita|بيتا,Shamy|شامي,Sourdough|سوردو,Rye|جاودار,Multigrain|متعدد الحبوب,Whole Wheat Baladi|بلدي أسمر,Lebanese|لبناني,Tortilla|تورتيلا,Naan|نان,Ciabatta|شباتا,Baguette|باجيت,Focaccia|فوكاتشيا,Brioche|بريوش,Oat|شوفان,Seeded|بالبذور,Sesame|بالسمسم", "5 pcs:1,10 pcs:1.9,20 pcs:3.6")
F("bakery", "toast", 30, "{v} Toast", "توست {v}", "White|أبيض,Brown|أسمر,Whole Wheat|قمح كامل,Multigrain|متعدد الحبوب,Sesame|بالسمسم,Seeded|بالبذور,Diet|دايت,Gluten Free|خالي من الجلوتين,Rye|جاودار,Milk|بالحليب,Oat|بالشوفان", "400 g:1,600 g:1.4,800 g:1.8,1 kg:2.2")
F("bakery", "toast", 28, "{v} Buns", "عيش {v}", "Burger|برجر,Hot Dog|هوت دوج,Slider|سلايدر,Brioche Burger|برجر بريوش,Sesame Burger|برجر بالسمسم,Whole Wheat Burger|برجر أسمر,Hoagie|هوجي,Dinner Rolls|رولز,Mini Rolls|ميني رولز", "4 pcs:1,6 pcs:1.4,12 pcs:2.5")
F("bakery", "pastry", 22, "{v} Croissant", "كرواسون {v}", "Butter|بالزبدة,Chocolate|بالشوكولاتة,Almond|باللوز,Cheese|بالجبنة,Zaatar|بالزعتر,Pistachio|بالفستق,Hazelnut|بالبندق,Strawberry|بالفراولة,Vanilla Custard|بالكاسترد,Turkey & Cheese|بالديك الرومي والجبنة", "1 pc:1,4 pcs:3.6,8 pcs:7")
F("bakery", "pastry", 24, "{v} Muffin", "مافن {v}", "Blueberry|التوت,Chocolate|الشوكولاتة,Vanilla|الفانيليا,Banana|الموز,Double Choc|دبل شوكولاتة,Lemon Poppy|الليمون,Carrot|الجزر,Apple Cinnamon|التفاح والقرفة", "1 pc:1,4 pcs:3.6,6 pcs:5.2")
F("bakery", "pastry", 20, "{v} Donut", "دونات {v}", "Glazed|مغطى,Chocolate|شوكولاتة,Strawberry|فراولة,Vanilla Cream|كريمة فانيليا,Cinnamon Sugar|قرفة وسكر,Caramel|كراميل,Hazelnut|بندق,Powdered|بودرة سكر", "1 pc:1,6 pcs:5,12 pcs:9.5")
F("bakery", "pastry", 26, "{v} Fatayer", "فطيرة {v}", "Cheese|جبنة,Spinach|سبانخ,Meat|لحمة,Zaatar|زعتر,Chicken|فراخ,Sausage|سجق,Pizza|بيتزا,Olive|زيتون", "1 pc:1,6 pcs:5,12 pcs:9.5")
F("bakery", "pastry", 30, "{v} Danish", "دانش {v}", "Cheese|جبنة,Apple|تفاح,Cherry|كرز,Custard|كاسترد,Chocolate|شوكولاتة,Raisin|زبيب", "1 pc:1,4 pcs:3.6")
F("bakery", "pastry", 35, "{v} Cinnamon Roll", "رول {v}", "Classic|القرفة,Glazed|القرفة بالجلازور,Pecan|البيكان,Chocolate|الشوكولاتة,Cream Cheese|كريم تشيز", "1 pc:1,4 pcs:3.6")
F("bakery", "cake", 40, "{v} Cake Slice", "شريحة كيك {v}", "Chocolate|شوكولاتة,Vanilla|فانيليا,Red Velvet|ريد فلفت,Carrot|جزر,Lemon|ليمون,Strawberry|فراولة,Banana|موز,Tiramisu|تيراميسو,Cheesecake|تشيز كيك,Black Forest|بلاك فورست,Cookies & Cream|كوكيز آند كريم,Pistachio|فستق,Coffee|قهوة,Hazelnut|بندق,Coconut|جوز الهند", "1 pc:1,4 pcs:3.6,1 kg:11")
F("bakery", "cake", 22, "{v} Cupcake", "كب كيك {v}", "Vanilla|فانيليا,Chocolate|شوكولاتة,Strawberry|فراولة,Red Velvet|ريد فلفت,Lemon|ليمون,Caramel|كراميل,Oreo Style|كوكيز,Funfetti|ملون,Coffee|قهوة,Coconut|جوز الهند", "4 pcs:1,6 pcs:1.4,12 pcs:2.6")
F("bakery", "cake", 28, "{v} Fresh Cookies", "كوكيز {v}", "Chocolate Chip|بالشوكولاتة,Oat Raisin|شوفان وزبيب,Double Choc|دبل شوكولاتة,Peanut Butter|زبدة فول سوداني,Almond|لوز,Sugar|سكر,Pistachio|فستق", "4 pcs:1,6 pcs:1.4,12 pcs:2.6")
F("bakery", "cake", 28, "{v} Brownies", "براونيز {v}", "Classic|كلاسيك,Walnut|بالجوز,Hazelnut|بالبندق,Caramel|بالكراميل,White Chocolate|بالشوكولاتة البيضاء", "4 pcs:1,6 pcs:1.4,12 pcs:2.6")
F("bakery", "cake", 45, "{v}", "{v}", "Basbousa|بسبوسة,Konafa|كنافة,Baklava|بقلاوة,Qatayef|قطايف,Balah El Sham|بلح الشام,Zalabia|زلابية,Konafa with Cream|كنافة بالقشطة,Roz Bel Laban Cake|أرز بلبن كيك,Mahalabiya Cake|كيك مهلبية,Eclair|إكلير", "250 g:.55,500 g:1,1 kg:1.9")
F("bakery", "rusk", 30, "{v} Rusk", "بقسماط {v}", "Butter|بالزبدة,Sesame|بالسمسم,Anise|باليانسون,Milk|بالحليب,Coconut|بجوز الهند,Chocolate|بالشوكولاتة,Cinnamon|بالقرفة,Cardamom|بالحبهان,Whole Wheat|أسمر,Orange|بالبرتقال", "200 g:.7,400 g:1.3,800 g:2.4")
F("bakery", "rusk", 25, "{v} Kaak", "كعك {v}", "Plain|سادة,Sesame|بالسمسم,Date|بالعجوة,Sweet|حلو,Cheese|بالجبنة,Anise|باليانسون,Butter|بالزبدة", "250 g:1,500 g:1.8")

# ------------------------------------------------------------------ COFFEE & TEA
CF = "Classic|كلاسيك,Dark Roast|تحميص غامق,Medium Roast|تحميص متوسط,Decaf|خالي من الكافيين,Arabica|عربيكا,Robusta|روبوستا,Colombian|كولومبي,Ethiopian|إثيوبي,Brazilian|برازيلي,Hazelnut|بالبندق,Vanilla|بالفانيليا,Cardamom|بالحبهان,House Blend|هاوس بلند"
F("coffee", "coffee", 180, "{v} Espresso Beans", "حبوب إسبريسو {v}", CF, "250 g:1,500 g:1.9,1 kg:3.6")
F("coffee", "coffee", 150, "{v} Ground Coffee", "بن مطحون {v}", CF, "200 g:1,500 g:2.3,1 kg:4.3")
F("coffee", "coffee", 70, "{v} Turkish Coffee", "قهوة تركي {v}", "Plain|سادة,Medium|وسط,Dark|غامق,Cardamom|بالحبهان,Hazelnut|بالبندق,Vanilla|بالفانيليا,Mastic|بالمستكة,Brazilian|برازيلي", "100 g:.6,250 g:1.4,500 g:2.6")
F("coffee", "coffee", 120, "{v} Instant Coffee", "قهوة سريعة التحضير {v}", "Classic|كلاسيك,Gold|جولد,Decaf|خالي من الكافيين,Strong|ستورنج,Mild|معتدل,Cappuccino|كابتشينو,Latte|لاتيه,Mocha|موكا", "50 g:.5,100 g:1,200 g:1.9")
F("coffee", "coffee", 48, "3-in-1 {v} Coffee", "قهوة 3 في 1 {v}", "Classic|كلاسيك,Hazelnut|بندق,Vanilla|فانيليا,Caramel|كراميل,Mocha|موكا,Strong|ستورنج,Light|لايت,Latte|لاتيه,Cappuccino|كابتشينو", "10 sachets:1,20 sachets:1.9,30 sachets:2.7")
F("coffee", "coffee", 160, "{v} Coffee Capsules", "كبسولات قهوة {v}", "Espresso Intenso|إسبريسو قوي,Ristretto|ريستريتو,Lungo|لونجو,Decaf|بدون كافيين,Vanilla|فانيليا,Caramel|كراميل,Hazelnut|بندق,Chocolate|شوكولاتة", "10 capsules:1,20 capsules:1.9,50 capsules:4.5")
F("coffee", "coffee", 60, "Cold Brew {v}", "كولد برو {v}", "Original|أصلي,Latte|لاتيه,Mocha|موكا,Americano|أمريكانو,Caramel Macchiato|كراميل ماكياتو,Vanilla Latte|فانيليا لاتيه,Iced Coffee|آيس كوفي", "250 ml:1,330 ml:1.3,1 L:3.4")
F("coffee", "tea", 55, "{v} Black Tea Bags", "شاي أسود أكياس {v}", "Classic|كلاسيك,Earl Grey|إيرل جراي,English Breakfast|إنجلش بريكفاست,Ceylon|سيلاني,Assam|آسام,Strong|مركز,Mint|بالنعناع,Lemon|بالليمون,Cardamom|بالحبهان,Cinnamon|بالقرفة,Peach|بالخوخ,Jasmine|بالياسمين", "25 bags:1,50 bags:1.9,100 bags:3.6")
F("coffee", "tea", 65, "{v} Loose Black Tea", "شاي أسود سايب {v}", "Classic|كلاسيك,Strong|مركز,Ceylon|سيلاني,Earl Grey|إيرل جراي,Cardamom|بالحبهان,Kenyan|كيني", "250 g:1,500 g:1.9,1 kg:3.6")
F("coffee", "tea", 50, "{v} Green Tea", "شاي أخضر {v}", "Classic|كلاسيك,Mint|بالنعناع,Lemon|بالليمون,Jasmine|بالياسمين,Ginger|بالزنجبيل,Pomegranate|بالرمان,Honey|بالعسل,Matcha|ماتشا,Sencha|سينشا,Peach|بالخوخ,Mixed Berries|بالتوت", "20 bags:1,40 bags:1.8,100 bags:4")
F("coffee", "herbal", 40, "{v} Herbal Tea", "{v} أعشاب", "Chamomile|بابونج,Hibiscus (Karkadeh)|كركديه,Mint|نعناع,Anise|ينسون,Fennel|شمر,Cinnamon|قرفة,Ginger|زنجبيل,Lemon Balm|ملسا,Sage|مريمية,Thyme|زعتر,Cumin|كمون,Fenugreek|حلبة,Rose|ورد,Lavender|لافندر,Marjoram|بردقوش,Black Seed|حبة البركة", "20 bags:1,40 bags:1.8,100 g:1.2")
F("coffee", "herbal", 85, "{v}", "{v}", "Hot Chocolate|هوت شوكليت,White Hot Chocolate|هوت شوكليت أبيض,Sahlab|سحلب,Malted Drink|مشروب الشعير,Cocoa Powder|كاكاو بودر,Chocolate Spread Drink Mix|مشروب شوكولاتة,Instant Ginger Drink|مشروب زنجبيل,Cinnamon Drink|مشروب قرفة", "250 g:1,500 g:1.8,1 kg:3.4")
F("coffee", "syrup", 140, "{v} Syrup", "سيرب {v}", "Hazelnut|بندق,Vanilla|فانيليا,Caramel|كراميل,Irish Cream|آيريش كريم,Mocha|موكا,Pumpkin Spice|بامبكن سبايس,Coconut|جوز الهند,Gingerbread|جنجر بريد,Sugar-Free Vanilla|فانيليا بدون سكر,Salted Caramel|كراميل مملح", "250 ml:.6,750 ml:1.5,1 L:1.9")
F("coffee", "syrup", 65, "{v} Coffee Creamer", "مبيض قهوة {v}", "Original|أصلي,Vanilla|فانيليا,Hazelnut|بندق,Caramel|كراميل,Light|لايت", "200 g:.6,400 g:1,1 kg:2.2")
F("coffee", "syrup", 35, "{v}", "{v}", "Brown Sugar Sticks|سكر بني أعواد,White Sugar Sticks|سكر أبيض أعواد,Sweetener Sticks|محلي أعواد,Stevia Sticks|ستيفيا أعواد,Honey Sticks|عسل أعواد", "20 sticks:1,50 sticks:2.2,100 sticks:4")

# ------------------------------------------------------------------ BEVERAGES
SODA = "Cola|كولا,Cola Zero|كولا زيرو,Lemon Lime|ليمون,Orange|برتقال,Cream Soda|كريم صودا,Ginger Ale|جينجر أيل,Tonic|تونيك,Grape|عنب,Apple|تفاح,Strawberry|فراولة,Pineapple|أناناس,Mandarin|يوسفي,Tropical|تروبيكال,Cherry|كرز,Peach|خوخ,Mango|مانجو"
JUICE = "Orange|برتقال,Mango|مانجو,Apple|تفاح,Guava|جوافة,Pineapple|أناناس,Strawberry|فراولة,Peach|خوخ,Pomegranate|رمان,Mixed Berry|توت مشكل,Cocktail|كوكتيل,Lemon Mint|ليمون بالنعناع,Carrot Orange|جزر وبرتقال,Tamarind|تمر هندي,Sugarcane|قصب,Kiwi|كيوي,Banana Milk|موز باللبن"
F("drinks", "water", 7, "{v} Water", "مياه {v}", "Natural|طبيعية,Alkaline|قلوية,Mineral|معدنية,Vitamin Enhanced|بالفيتامينات", "330 ml:.6,600 ml:1,1.5 L:1.8,5 L:5,8 L:7.5")
F("drinks", "water", 18, "Sparkling Water {v}", "مياه غازية {v}", "Plain|سادة,Lemon|ليمون,Lime|ليمون أخضر,Berry|توت,Peach|خوخ", "250 ml:.8,330 ml:1,1 L:2.6")
F("drinks", "soda", 17, "{v} Soft Drink", "مشروب {v}", SODA, "250 ml:.85,330 ml:1,1 L:2.4,1.25 L:2.8,2.25 L:4.2")
F("drinks", "juice", 32, "{v} Juice", "عصير {v}", JUICE, "200 ml:.45,330 ml:.7,1 L:1.7,1.5 L:2.3")
F("drinks", "juice", 24, "{v} Nectar", "نكتار {v}", JUICE, "200 ml:.5,1 L:1.8,1.5 L:2.4")
F("drinks", "juice", 20, "{v} Kids Juice Box", "علبة عصير أطفال {v}", "Apple|تفاح,Orange|برتقال,Mango|مانجو,Strawberry|فراولة,Multi-fruit|متعدد الفواكه", "6 pcs:1,12 pcs:1.9,24 pcs:3.6")
F("drinks", "juice", 30, "{v}", "{v}", "Fresh Lemonade|ليمونادة طازجة,Mint Lemonade|ليمون بالنعناع,Strawberry Lemonade|ليمونادة فراولة,Orange Fresh|برتقال فريش,Tamarind Drink|تمر هندي,Hibiscus Drink|كركديه,Sobia|سوبيا,Qamar El Din|قمر الدين,Sugarcane Juice|عصير قصب,Carob Drink|خروب,Doum Drink|دوم,Licorice Drink|عرق سوس", "330 ml:.6,500 ml:1,1 L:1.8")
F("drinks", "juice", 40, "Coconut Water {v}", "ماء جوز الهند {v}", "Plain|سادة,Pineapple|أناناس,Mango|مانجو,Lychee|ليتشي", "330 ml:1,1 L:2.5")
F("drinks", "energy", 30, "{v} Energy Drink", "مشروب طاقة {v}", "Original|أصلي,Sugar Free|بدون سكر,Berry|توت,Tropical|تروبيكال,Watermelon|بطيخ,Citrus|حمضيات,Peach|خوخ", "250 ml:.8,330 ml:1,500 ml:1.5")
F("drinks", "energy", 25, "{v} Sports Drink", "مشروب رياضي {v}", "Orange|برتقال,Lemon Lime|ليمون,Berry|توت,Fruit Punch|فروت بانش,Blue Raspberry|توت أزرق,Tropical|تروبيكال", "500 ml:1,750 ml:1.4,1 L:1.8")
F("drinks", "energy", 55, "{v} Protein Shake", "مشروب بروتين {v}", "Chocolate|شوكولاتة,Vanilla|فانيليا,Strawberry|فراولة,Banana|موز,Coffee|قهوة,Salted Caramel|كراميل مملح", "250 ml:.9,330 ml:1.2")
F("drinks", "cold", 20, "{v} Iced Tea", "آيس تي {v}", "Peach|خوخ,Lemon|ليمون,Mint Lemon|ليمون بالنعناع,Raspberry|توت,Green Tea Honey|شاي أخضر بالعسل,Mango|مانجو,Black Tea|شاي أسود", "330 ml:.8,500 ml:1,1.5 L:2.3")
F("drinks", "cold", 18, "{v} Malt Drink", "مشروب شعير {v}", "Classic|كلاسيك,Lemon|ليمون,Apple|تفاح,Peach|خوخ,Pomegranate|رمان,Strawberry|فراولة", "330 ml:1,1 L:2.6")

# ------------------------------------------------------------------ SNACKS
F("snacks", "chips", 11, "{v} Potato Chips", "شيبسي {v}", "Salted|بالملح,Cheese|بالجبنة,Ketchup|بالكاتشب,Chili|بالشطة,BBQ|باربكيو,Sour Cream & Onion|كريمة وبصل,Vinegar|بالخل,Lime|بالليمون,Pizza|بيتزا,Ranch|رانش,Spicy Cheese|جبنة حارة,Tomato|بالطماطم", "40 g:1,80 g:1.9,150 g:3.2")
F("snacks", "chips", 25, "{v} Tortilla Chips", "تورتيلا شيبس {v}", "Nacho Cheese|ناتشو جبنة,Chili Lime|شطة وليمون,Salted|بالملح,Sweet Chili|سويت شيلي,BBQ|باربكيو", "100 g:1,200 g:1.8")
F("snacks", "chips", 20, "{v} Popcorn", "فشار {v}", "Salted|مملح,Butter|بالزبدة,Caramel|بالكراميل,Cheese|بالجبنة,Chocolate|بالشوكولاتة,Sweet & Salty|حلو ومالح,Spicy|حار", "60 g:.6,120 g:1,250 g:1.9")
F("snacks", "chips", 10, "{v}", "{v}", "Cheese Puffs|بفس جبنة,Corn Puffs|بفس ذرة,Salted Pretzels|بريتزل مملح,Cheese Pretzels|بريتزل جبنة,Pizza Rings|حلقات بيتزا,Breadsticks|أصابع خبز,Rice Crackers|كراكرز أرز,Cheese Crackers|كراكرز جبنة", "30 g:.6,60 g:1,120 g:1.8")
NUTS = [("Almonds", "لوز", 95, "Raw|نيء,Roasted|محمص,Salted|مملح,Honey Roasted|محمص بالعسل,Chocolate Coated|مغطى بالشوكولاتة"), ("Cashews", "كاجو", 120, "Raw|نيء,Roasted|محمص,Salted|مملح,Spicy|حار"), ("Pistachios", "فستق", 140, "Raw|نيء,Roasted Salted|محمص مملح,Shelled|مقشر,Lemon|بالليمون"), ("Peanuts", "فول سوداني", 22, "Raw|نيء,Roasted|محمص,Salted|مملح,Chili|بالشطة,BBQ|باربكيو,Coated|مغلف"), ("Hazelnuts", "بندق", 130, "Raw|نيء,Roasted|محمص"), ("Walnuts", "عين جمل", 150, "Raw|نيء,Shelled|مقشر"), ("Pecans", "بيكان", 220, "Raw|نيء,Roasted|محمص"), ("Macadamia", "مكاديميا", 300, "Raw|نيء,Roasted|محمص"), ("Mixed Nuts", "مكسرات مشكلة", 130, "Classic|كلاسيك,Premium|فاخرة,Fruit & Nut|مع فاكهة,Spicy|حارة"), ("Sunflower Seeds", "لب عباد الشمس", 40, "Salted|مملح,Roasted|محمص,Flavoured|منكه"), ("Pumpkin Seeds", "لب قرع", 80, "Raw|نيء,Roasted|محمص,Salted|مملح"), ("Watermelon Seeds", "لب بطيخ", 60, "Salted|مملح,Roasted|محمص,Spicy|حار"), ("Roasted Chickpeas", "حمص محمص", 45, "Salted|مملح,Spicy|حار,Lemon|بالليمون")]
for en, ar, p, v in NUTS:
    F("snacks", "nuts", p, "{v} " + en, ar + " {v}", v, "100 g:1,250 g:2.3,500 g:4.4")
F("snacks", "choc", 45, "{v} Chocolate Bar", "شوكولاتة {v}", "Dark 70%|داكنة 70%,Dark 85%|داكنة 85%,Dark with Almonds|داكنة باللوز,Dark Orange|داكنة بالبرتقال,Dark Mint|داكنة بالنعناع,Dark Sea Salt|داكنة بالملح,Milk|بالحليب,Milk Hazelnut|حليب وبندق,Milk Almond|حليب ولوز,Milk Caramel|حليب وكراميل,Milk Crispy|حليب مقرمشة,Milk Raisin|حليب وزبيب,White|بيضاء,White Almond|بيضاء باللوز,Caramel Filled|محشوة كراميل,Hazelnut Filled|محشوة بندق,Coconut|جوز الهند,Peanut|فول سوداني,Nougat|نوجا,Praline|برالين,Orange Filled|محشوة برتقال,Mint Filled|محشوة نعناع,Cookies|كوكيز,Biscuit Crunch|بسكويت مقرمش", "40 g:.5,80 g:1,200 g:2.3")
F("snacks", "choc", 14, "{v} Wafer", "ويفر {v}", "Classic|كلاسيك,Hazelnut|بندق,Coconut|جوز الهند,Dark|داكن,Milk|حليب,Strawberry|فراولة,Caramel|كراميل", "40 g:1,12 pcs:9,24 pcs:17")
F("snacks", "choc", 65, "{v} Pralines Box", "علبة برالين {v}", "Assorted|مشكلة,Dark|داكنة,Milk|حليب,Hazelnut|بندق,Truffle|تروفل", "150 g:1,250 g:1.6,500 g:3")
F("snacks", "biscuit", 20, "{v} Biscuits", "بسكويت {v}", "Butter|بالزبدة,Chocolate Chip|بقطع الشوكولاتة,Oat|بالشوفان,Digestive|دايجستف,Marie|ماري,Tea|شاي,Vanilla Cream|كريمة فانيليا,Chocolate Cream|كريمة شوكولاتة,Strawberry Cream|كريمة فراولة,Ginger|زنجبيل,Coconut|جوز الهند,Date Filled|محشو بالتمر,Shortbread|شورت بريد,Coffee|قهوة,Orange Sandwich|ساندويتش برتقال,Honey|عسل,Whole Wheat|قمح كامل,Sesame|سمسم,Almond|لوز,Lemon|ليمون,Hazelnut|بندق,Cheese Crackers|كراكرز جبنة,Salted Crackers|كراكرز مملح,Peanut Butter|زبدة فول سوداني,Maamoul|معمول", "100 g:1,200 g:1.8,400 g:3.3")
F("snacks", "biscuit", 40, "{v} Cookies", "كوكيز {v}", "Choc Chip|بقطع الشوكولاتة,Double Chocolate|دبل شوكولاتة,Oatmeal Raisin|شوفان وزبيب,Peanut Butter|زبدة فول سوداني,Butter|زبدة,Almond|لوز,Hazelnut|بندق,White Chocolate|شوكولاتة بيضاء", "150 g:.7,200 g:1,400 g:1.8")
F("snacks", "candy", 18, "{v}", "{v}", "Gummy Bears|جيلي دببة,Gummy Worms|جيلي ديدان,Sour Belts|حلوى حامضة,Jelly Rings|حلقات جيلي,Marshmallow|مارشميلو,Fruit Hard Candy|حلوى فواكه,Peppermint Candy|حلوى نعناع,Caramels|كراميل,Toffee|توفي,Lollipops|مصاصات,Cotton Candy|غزل بنات,Jelly Beans|جيلي بينز,Fizzy Cola Bottles|زجاجات كولا,Chocolate Drops|دراجيه شوكولاتة,Turkish Delight|راحة",
  "50 g:.6,100 g:1,200 g:1.8")
F("snacks", "candy", 12, "{v} Chewing Gum", "لبان {v}", "Mint|نعناع,Spearmint|سبيرمنت,Fruit|فواكه,Bubble|بابل جم,Sugar-Free Mint|بدون سكر نعناع,Cinnamon|قرفة,Strawberry|فراولة,Watermelon|بطيخ", "1 pack:1,5 packs:4.5,12 packs:10")
F("snacks", "biscuit", 25, "{v} Bar", "لوح {v}", "Oat Honey Granola|جرانولا شوفان وعسل,Choc Chip Granola|جرانولا شوكولاتة,Peanut Granola|جرانولا فول سوداني,Almond Granola|جرانولا لوز,Fruit Cereal|سيريال فواكه,Chocolate Protein|بروتين شوكولاتة,Cookie Protein|بروتين كوكيز,Peanut Protein|بروتين فول سوداني,Vanilla Protein|بروتين فانيليا", "1 pc:1,6 pcs:5.4,12 pcs:10")
F("snacks", "candy", 30, "{v} Halawa", "حلاوة {v}", "Plain|سادة,Pistachio|بالفستق,Chocolate|بالشوكولاتة,Almond|باللوز,Vanilla|بالفانيليا,Tahini Swirl|دوبل", "100 g:.5,250 g:1.1,500 g:2")

# ------------------------------------------------------------------ PANTRY
F("rice", "rice", 55, "{v} Rice", "أرز {v}", "Basmati White|بسمتي أبيض,Basmati Sella|بسمتي سيلا,Basmati Brown|بسمتي أسمر,Premium Basmati|بسمتي فاخر,Egyptian|مصري,Jasmine|ياسمين,Short Grain|حبة قصيرة,Long Grain|حبة طويلة,Parboiled|مسلوق,Wild|بري", "500 g:.55,1 kg:1,2 kg:1.9,5 kg:4.5")
F("rice", "rice", 36, "{v}", "{v}", "Yellow Lentils|عدس أصفر,Brown Lentils|عدس بجبة,Green Lentils|عدس أخضر,Chickpeas|حمص,White Beans|فاصوليا بيضاء,Fava Beans|فول حراتي,Kidney Beans|فاصوليا حمراء,Black Beans|فاصوليا سوداء,Split Peas|بسلة مجففة,Lupin Beans|ترمس,Freekeh|فريك,Fine Bulgur|برغل ناعم,Coarse Bulgur|برغل خشن,Couscous|كسكسي,Rolled Oats|شوفان,Quick Oats|شوفان سريع,Steel Cut Oats|شوفان مجروش,Quinoa|كينوا,Barley|شعير,Millet|دخن,Cornmeal|ذرة مجروشة,Wheat Berries|قمح", "500 g:.55,1 kg:1,2 kg:1.9")
F("pasta", "pasta", 16, "{v} Pasta", "مكرونة {v}", "Spaghetti|اسباجيتي,Penne|بيني,Fusilli|فوسيلي,Macaroni|مكرونة,Elbows|كوعين,Farfalle|فارفالي,Fettuccine|فيتوتشيني,Linguine|لينجويني,Lasagna|لازانيا,Vermicelli|شعرية,Orzo|لسان عصفور,Shells|صدف,Rigatoni|ريجاتوني,Tagliatelle|تاليتيلي,Angel Hair|شعر الملاك,Egyptian Short|مصرية قصيرة,Egyptian Pipes|أنابيب", "250 g:.65,400 g:1,500 g:1.2,1 kg:2.2")
F("pasta", "pasta", 22, "Whole Wheat {v} Pasta", "مكرونة {v} أسمر", "Spaghetti|اسباجيتي,Penne|بيني,Fusilli|فوسيلي,Macaroni|مكرونة,Farfalle|فارفالي,Fettuccine|فيتوتشيني,Lasagna|لازانيا,Elbows|كوعين", "400 g:1,500 g:1.2,1 kg:2.2")
F("pasta", "pasta", 8, "{v} Instant Noodles", "نودلز {v}", "Chicken|فراخ,Beef|لحمة,Shrimp|جمبري,Vegetable|خضار,Spicy|حار,Tomato|طماطم,Cheese|جبنة,Curry|كاري", "1 pc:1,5 pcs:4.6,12 pcs:10.5")
F("oil", "oil", 70, "{v} Oil", "زيت {v}", "Sunflower|دوار الشمس,Corn|ذرة,Extra Virgin Olive|زيتون بكر ممتاز,Pure Olive|زيتون نقي,Canola|كانولا,Soybean|صويا,Vegetable|نباتي,Coconut|جوز الهند,Sesame|سمسم,Avocado|أفوكادو,Grapeseed|بذور العنب,Black Seed|حبة البركة", "250 ml:.4,500 ml:.75,700 ml:1,1.5 L:2,3 L:3.8")
F("oil", "oil", 32, "{v}", "{v}", "White Sugar|سكر أبيض,Brown Sugar|سكر بني,Icing Sugar|سكر ناعم,Cube Sugar|سكر مكعبات,Sea Salt|ملح بحري,Table Salt|ملح طعام,Himalayan Salt|ملح هيمالايا,Iodized Salt|ملح يودي,Coarse Salt|ملح خشن,Stevia Sweetener|محلي ستيفيا,Sucralose Sweetener|محلي سكرالوز,Molasses|عسل أسود", "500 g:.55,1 kg:1,2 kg:1.9")
F("oil", "oil", 28, "{v} Flour", "دقيق {v}", "All-Purpose|متعدد الاستخدامات,Whole Wheat|قمح كامل,Self-Raising|ذاتي الارتفاع,Corn|ذرة,Rice|أرز,Chickpea|حمص,Fine Semolina|سميد ناعم,Coarse Semolina|سميد خشن,Bread|خبز,Cake|كيك,Almond|لوز,Starch|نشا", "500 g:.55,1 kg:1,2 kg:1.9,5 kg:4.5")
CAN = [("Tuna in Oil", "تونة بالزيت", 55), ("Tuna in Water", "تونة بالماء", 55), ("Tuna Chunks", "تونة قطع", 60), ("Tuna Flakes", "تونة مفتتة", 50), ("Spicy Tuna", "تونة حارة", 58), ("Sardines in Oil", "سردين بالزيت", 30), ("Sardines in Tomato", "سردين بالطماطم", 30), ("Spicy Sardines", "سردين حار", 32), ("Plain Fava Beans", "فول سادة", 16), ("Fava Beans with Cumin", "فول بالكمون", 17), ("Spicy Fava Beans", "فول حار", 17), ("Canned Chickpeas", "حمص معلب", 20), ("Canned White Beans", "فاصوليا بيضاء معلبة", 20), ("Canned Kidney Beans", "فاصوليا حمراء معلبة", 22), ("Sweet Corn", "ذرة حلوة", 28), ("Canned Mushrooms", "مشروم معلب", 35), ("Canned Peas", "بسلة معلبة", 22), ("Canned Green Beans", "فاصوليا خضراء معلبة", 24), ("Mixed Vegetables", "خضروات مشكلة", 24), ("Diced Tomatoes", "طماطم مقطعة", 22), ("Tomato Paste", "صلصة طماطم", 14), ("Tomato Sauce", "صوص طماطم", 16), ("Green Olives", "زيتون أخضر", 40), ("Black Olives", "زيتون أسود", 42), ("Stuffed Olives", "زيتون محشي", 45), ("Cucumber Pickles", "خيار مخلل", 25), ("Mixed Pickles", "مخلل مشكل", 25), ("Pickled Turnip", "لفت مخلل", 25), ("Pickled Lemon", "ليمون مخلل", 30), ("Pickled Eggplant", "باذنجان مخلل", 28), ("Jalapeno Slices", "هالبينو", 35), ("Hummus", "حمص طحينة", 22), ("Tahini", "طحينة", 65), ("Fruit Cocktail", "فواكه كوكتيل", 45), ("Peach Halves", "خوخ", 45), ("Pineapple Slices", "أناناس", 40), ("Coconut Milk", "حليب جوز الهند", 45), ("Condensed Milk", "لبن مكثف", 30), ("Evaporated Milk", "لبن مبخر", 28), ("Cream of Mushroom Soup", "شوربة مشروم", 25), ("Stuffed Vine Leaves", "ورق عنب", 40), ("Artichoke Hearts", "قلوب خرشوف", 55), ("Baby Corn", "ذرة صغيرة", 30), ("Roasted Peppers", "فلفل مشوي", 40), ("Capers", "كابرز", 50), ("Anchovies", "أنشوجة", 60), ("Salmon Canned", "سلمون معلب", 90), ("Cooked Lentils", "عدس مطبوخ", 22), ("Baked Beans", "فاصوليا بالصلصة", 24), ("Sun-Dried Tomatoes", "طماطم مجففة", 55)]
for en, ar, p in CAN:
    F("canned", "canned", p, en, ar, "", "160 g:.6,400 g:1,800 g:1.8")
SP = [("Black Pepper", "فلفل أسود"), ("White Pepper", "فلفل أبيض"), ("Cumin", "كمون"), ("Coriander", "كزبرة"), ("Cardamom", "حبهان"), ("Cinnamon", "قرفة"), ("Turmeric", "كركم"), ("Sweet Paprika", "بابريكا حلوة"), ("Smoked Paprika", "بابريكا مدخنة"), ("Hot Paprika", "بابريكا حارة"), ("Chili Flakes", "شطة مجروشة"), ("Garlic Powder", "بودرة ثوم"), ("Onion Powder", "بودرة بصل"), ("Ground Ginger", "زنجبيل مطحون"), ("Nutmeg", "جوزة الطيب"), ("Cloves", "قرنفل"), ("Bay Leaves", "ورق لورا"), ("Oregano", "أوريجانو"), ("Thyme", "زعتر"), ("Basil", "ريحان مجفف"), ("Rosemary", "روزماري"), ("Mixed Herbs", "أعشاب مشكلة"), ("Seven Spice", "سبع بهارات"), ("Kebab Spice", "بهارات كباب"), ("Fish Spice", "بهارات سمك"), ("Molokhia Spice", "بهارات ملوخية"), ("Biryani Masala", "برياني ماسالا"), ("Curry Powder", "كاري"), ("Garam Masala", "جرام ماسالا"), ("Chicken Seasoning", "بهارات فراخ"), ("Sumac", "سماق"), ("Zaatar Mix", "زعتر مشكل"), ("Dukkah", "دقة"), ("Vanilla Powder", "فانيليا"), ("Baking Powder", "بيكنج بودر"), ("Baking Soda", "بيكربونات"), ("Dry Yeast", "خميرة جافة"), ("Aniseed", "يانسون"), ("Fennel Seeds", "شمر"), ("Caraway", "كراوية"), ("Fenugreek", "حلبة"), ("Black Seeds", "حبة البركة"), ("Sesame Seeds", "سمسم"), ("Mastic", "مستكة"), ("Saffron", "زعفران")]
for en, ar in SP:
    F("spices", "spices", 30, en, ar, "", "30 g:.6,50 g:1,100 g:1.8,250 g:4")
SAU = [("Tomato Ketchup", "كاتشب", 24), ("Classic Mayonnaise", "مايونيز كلاسيك", 30), ("Light Mayonnaise", "مايونيز لايت", 32), ("Garlic Mayonnaise", "مايونيز بالثوم", 32), ("Mustard", "مستردة", 25), ("BBQ Sauce", "صوص باربكيو", 30), ("Hot Sauce", "صوص حار", 28), ("Chili Sauce", "صوص شطة", 28), ("Soy Sauce", "صويا صوص", 30), ("White Vinegar", "خل أبيض", 12), ("Apple Vinegar", "خل تفاح", 35), ("Balsamic Vinegar", "خل بلسمك", 60), ("Tahini Sauce", "صوص طحينة", 30), ("Pesto", "بيستو", 65), ("Tomato Basil Pasta Sauce", "صوص مكرونة طماطم وريحان", 35), ("Arrabbiata Pasta Sauce", "صوص أرابياتا", 35), ("Bolognese Sauce", "صوص بولونيز", 40), ("Alfredo Sauce", "صوص ألفريدو", 45), ("Ranch Dressing", "رانش", 40), ("Caesar Dressing", "سيزر", 40), ("Thousand Island", "ثاوزند أيلاند", 40), ("Worcestershire", "ووستر شير", 45), ("Teriyaki Sauce", "تيرياكي", 40), ("Sweet Chili Sauce", "سويت شيلي", 32), ("Cheese Sauce", "صوص جبنة", 35), ("Garlic Sauce", "صوص ثوم", 30), ("Harissa", "هريسة", 28), ("Shatta", "شطة", 20), ("Date Syrup", "دبس تمر", 40), ("Pomegranate Molasses", "دبس رمان", 45)]
for en, ar, p in SAU:
    F("sauces", "sauces", p, en, ar, "", "250 g:.7,500 g:1,1 kg:1.8")
F("spreads", "spreads", 130, "{v} Honey", "عسل {v}", "Clover|برسيم,Orange Blossom|زهور برتقال,Black Seed|حبة البركة,Sidr|سدر,Acacia|أكاسيا,Wildflower|زهور برية,Citrus|موالح,Cotton|قطن", "250 g:.55,500 g:1,1 kg:1.9")
F("spreads", "spreads", 38, "{v} Jam", "مربى {v}", "Strawberry|فراولة,Apricot|مشمش,Fig|تين,Mixed Fruit|فواكه مشكلة,Orange Marmalade|برتقال,Blueberry|توت أزرق,Cherry|كرز,Peach|خوخ,Rose|ورد,Carrot|جزر,Quince|سفرجل,Apple|تفاح", "200 g:.6,350 g:1,800 g:2.1")
F("spreads", "spreads", 60, "{v} Chocolate Spread", "شوكولاتة للدهن {v}", "Hazelnut|بالبندق,Milk|بالحليب,White|بيضاء,Dark|داكنة,Duo|دوو,Cocoa|كاكاو", "200 g:.6,350 g:1,750 g:2")
F("spreads", "spreads", 75, "{v} Peanut Butter", "زبدة فول سوداني {v}", "Creamy|كريمي,Crunchy|مقرمش,Natural|طبيعي,Chocolate|بالشوكولاتة,Honey|بالعسل", "200 g:.6,340 g:1,500 g:1.4")
F("spreads", "spreads", 45, "{v} Cereal", "سيريال {v}", "Corn Flakes|كورن فليكس,Choco Rice|أرز بالشوكولاتة,Honey Loops|حلقات العسل,Muesli|موسلي,Honey Granola|جرانولا بالعسل,Choco Granola|جرانولا شوكولاتة,Oat Bran|نخالة الشوفان,Wheat Biscuits|بسكويت القمح,Chocolate Balls|كرات شوكولاتة,Fruit Rings|حلقات فواكه,Bran Flakes|نخالة,Cinnamon Squares|مربعات القرفة", "250 g:.6,500 g:1,750 g:1.4")

# ------------------------------------------------------------------ FROZEN
F("frozen", "veg", 30, "Frozen {v}", "{v} مجمد", "Peas|بسلة,Mixed Vegetables|خضروات مشكلة,Green Beans|فاصوليا خضراء,Whole Okra|بامية كاملة,Cut Okra|بامية مقطعة,Chopped Molokhia|ملوخية مفرومة,Whole Molokhia|ملوخية ورق,Spinach|سبانخ,Sweet Corn|ذرة,Broccoli|بروكلي,Cauliflower|قرنبيط,Carrots|جزر,Peas & Carrots|بسلة وجزر,Artichoke|خرشوف,Stuffed Vine Leaves|ورق عنب,Zucchini|كوسة", "450 g:1,1 kg:2")
F("frozen", "veg", 55, "Frozen {v}", "{v} مجمدة", "French Fries Straight|بطاطس مستقيمة,French Fries Crinkle|بطاطس مموجة,Steak Fries|بطاطس ستيك,Potato Wedges|بطاطس ويدجز,Shoestring Fries|بطاطس رفيعة,Hash Browns|هاش براونز,Potato Croquettes|كروكيت بطاطس,Mashed Potato|بطاطس مهروسة", "450 g:.6,750 g:1,1 kg:1.3,2.5 kg:3")
F("frozen", "meat", 90, "Frozen Chicken {v}", "فراخ {v} مجمدة", "Nuggets|ناجتس,Spicy Nuggets|ناجتس حار,Crispy Nuggets|ناجتس مقرمش,Cheese Nuggets|ناجتس بالجبنة,Breast Fillets|صدور,Strips|ستريبس,Drumsticks|أوراك,Wings|أجنحة,BBQ Wings|أجنحة باربكيو,Hot Wings|أجنحة حارة,Pane|بانيه,Spicy Pane|بانيه حار,Shawarma|شاورما,Cordon Bleu|كوردون بلو,Burger|برجر,Whole Chicken|فرخة كاملة", "400 g:.8,800 g:1.5,1 kg:1.9")
F("frozen", "meat", 110, "Frozen {v}", "{v} مجمد", "Beef Burger|برجر لحم,Jumbo Burger|برجر جامبو,Mini Burgers|ميني برجر,Kofta|كفتة,Beef Sausages|سجق لحم,Chicken Sausages|سجق فراخ,Spicy Sausages|سجق حار,Hot Dogs|هوت دوج,Minced Beef|لحم مفروم,Beef Strips|شرائح لحم,Beef Shawarma|شاورما لحم,Beef Steak|ستيك,Liver|كبدة,Beef Cubes|مكعبات لحم,Lamb Chops|ريش ضاني", "400 g:.8,500 g:1,1 kg:1.9")
F("frozen", "seafood", 120, "Frozen {v}", "{v} مجمد", "Basa Fillet|فيليه باسا,Hake Fillet|فيليه هيك,Tilapia Fillet|فيليه بلطي,Salmon Fillet|فيليه سلمون,Cod Fillet|فيليه قد,Peeled Shrimp|جمبري مقشر,Jumbo Shrimp|جمبري جامبو,Cooked Shrimp|جمبري مطبوخ,Calamari Rings|كالاماري,Fish Fingers|أصابع سمك,Crab Sticks|كابوريا,Tuna Steak|ستيك تونة,Mixed Seafood|مأكولات بحرية مشكلة,Sardines|سردين,Mackerel|ماكريل", "250 g:.55,500 g:1,1 kg:1.9")
F("frozen", "ready", 85, "Frozen {v} Pizza", "بيتزا {v} مجمدة", "Margherita|مارجريتا,Pepperoni|ببروني,Cheese|جبنة,Vegetable|خضار,BBQ Chicken|باربكيو فراخ,Mixed|مشكلة,Four Cheese|أربع أجبان,Mushroom|مشروم", "300 g:.8,400 g:1,600 g:1.5")
F("frozen", "ready", 50, "Frozen {v}", "{v} مجمد", "Cheese Sambousek|سمبوسك جبنة,Meat Sambousek|سمبوسك لحمة,Chicken Sambousek|سمبوسك فراخ,Spinach Sambousek|سمبوسك سبانخ,Vegetable Spring Rolls|سبرينج رول خضار,Chicken Spring Rolls|سبرينج رول فراخ,Mozzarella Sticks|أصابع موزاريلا,Onion Rings|حلقات بصل,Cheese Rolls|رولات جبنة,Puff Pastry|عجينة بف باستري,Phyllo Dough|عجينة فيلو,Kunafa Dough|عجينة كنافة,Samosa|سمبوسة,Falafel|فلافل,Meat Kobeba|كبيبة,Mini Pizza Bites|ميني بيتزا,Corn Dogs|كورن دوج", "10 pcs:1,20 pcs:1.8,500 g:1.2")
F("frozen", "ice", 70, "{v} Ice Cream", "آيس كريم {v}", "Vanilla|فانيليا,Chocolate|شوكولاتة,Strawberry|فراولة,Mango|مانجو,Pistachio|فستق,Cookies & Cream|كوكيز آند كريم,Caramel|كراميل,Coffee|قهوة,Hazelnut|بندق,Mint Choc Chip|نعناع وشوكولاتة,Lemon Sorbet|سوربيه ليمون,Banana|موز,Coconut|جوز الهند,Dulce de Leche|دولسي دي ليتشي", "500 ml:1,1 L:1.8,2 L:3.3")
F("frozen", "ice", 60, "{v} Ice Cream Sticks", "آيس كريم أعواد {v}", "Vanilla|فانيليا,Chocolate|شوكولاتة,Strawberry|فراولة,Mango|مانجو,Almond|لوز,Caramel|كراميل,Cookies|كوكيز,Fruit Mix|فواكه,Coffee|قهوة,Coconut|جوز الهند", "4 pcs:1,6 pcs:1.4,12 pcs:2.6")
F("frozen", "ice", 45, "Frozen {v}", "{v} مجمدة", "Strawberries|فراولة,Mango|مانجو,Mixed Berries|توت مشكل,Blueberries|توت أزرق,Raspberries|توت,Peaches|خوخ,Pineapple|أناناس,Bananas|موز,Avocado|أفوكادو,Cherries|كرز", "400 g:1,1 kg:2.2")
F("frozen", "ice", 15, "{v}", "{v}", "Ice Cubes|مكعبات ثلج,Crushed Ice|ثلج مجروش,Ice Pops Mini|ثلج بالفواكه", "1 kg:1,2 kg:1.8,5 kg:4")

# ------------------------------------------------------------------ PERSONAL CARE
HAIR = "Normal Hair|للشعر العادي,Dry Hair|للشعر الجاف,Oily Hair|للشعر الدهني,Anti-Dandruff|ضد القشرة,Color Protect|حماية اللون,Volume|كثافة,Repair|ترميم,Keratin|كيراتين,Argan Oil|زيت الأرجان,Coconut|جوز الهند,Kids|أطفال,Baby|بيبي"
F("hair", "hair", 85, "Shampoo {v}", "شامبو {v}", HAIR, "200 ml:.6,400 ml:1,700 ml:1.6")
F("hair", "hair", 85, "Conditioner {v}", "بلسم {v}", HAIR, "200 ml:.6,400 ml:1,700 ml:1.6")
F("hair", "hair", 110, "Hair Mask {v}", "ماسك شعر {v}", "Repair|ترميم,Keratin|كيراتين,Argan Oil|أرجان,Coconut|جوز الهند,Nourishing|تغذية,Anti-Frizz|ضد الهيشان", "200 ml:.7,500 ml:1.5")
F("hair", "hair", 90, "{v}", "{v}", "Hair Oil Argan|زيت شعر أرجان,Hair Oil Coconut|زيت شعر جوز الهند,Hair Serum|سيرم شعر,Styling Gel|جل شعر,Hair Spray|سبراي شعر,Hair Wax|واكس شعر,Leave-in Cream|كريم بدون شطف,Dry Shampoo|شامبو جاف", "100 ml:.6,200 ml:1,400 ml:1.7")
BODY = "Fresh|فريش,Lavender|لافندر,Rose|ورد,Vanilla|فانيليا,Coconut|جوز الهند,Aloe Vera|ألوفيرا,Citrus|حمضيات,Musk|مسك,Ocean|محيط,Sport For Men|رياضي للرجال,Oud|عود,Cotton Flower|زهرة القطن,Argan|أرجان,Milk & Honey|حليب وعسل"
F("body", "body", 70, "Shower Gel {v}", "جل استحمام {v}", BODY, "250 ml:.6,500 ml:1,750 ml:1.4")
F("body", "body", 40, "Body Lotion {v}", "لوشن جسم {v}", BODY, "200 ml:.6,400 ml:1,500 ml:1.2")
F("body", "body", 45, "{v} Bar Soap", "صابون {v}", "Classic|كلاسيك,Moisturizing|مرطب,Aloe|ألوفيرا,Olive Oil|زيت الزيتون,Milk & Honey|حليب وعسل,Antibacterial|مضاد للبكتيريا,Sandalwood|صندل,Rose|ورد,Black Seed|حبة البركة,Charcoal|فحم", "100 g:.4,4 pcs:1,6 pcs:1.4")
F("body", "body", 40, "Hand Wash {v}", "سائل غسيل اليدين {v}", "Lemon|ليمون,Antibacterial|مضاد للبكتيريا,Aloe|ألوفيرا,Rose|ورد,Lavender|لافندر,Sensitive|للبشرة الحساسة,Coconut|جوز الهند,Fresh|فريش,Green Apple|تفاح أخضر,Vanilla|فانيليا", "250 ml:.6,500 ml:1,1 L:1.8")
F("oral", "oral", 38, "{v} Toothpaste", "معجون أسنان {v}", "Whitening|تبييض,Fresh Mint|نعناع منعش,Cavity Protection|حماية من التسوس,Sensitive|للأسنان الحساسة,Herbal|أعشاب,Charcoal|فحم,Kids Strawberry|أطفال فراولة,Gum Care|عناية اللثة,Total Care|عناية شاملة,Natural|طبيعي", "50 ml:.6,75 ml:1,100 ml:1.3,150 ml:1.8")
F("oral", "oral", 25, "{v} Toothbrush", "فرشاة أسنان {v}", "Soft|ناعمة,Medium|متوسطة,Hard|قاسية,Sensitive|للحساسية,Kids|أطفال,Charcoal|فحم,Whitening|تبييض", "1 pc:1,2 pcs:1.8,3 pcs:2.5")
F("oral", "oral", 65, "{v} Mouthwash", "غسول فم {v}", "Fresh Mint|نعناع,Cool Mint|نعناع بارد,Whitening|تبييض,Sensitive|للحساسية,Alcohol-Free|بدون كحول,Herbal|أعشاب,Cavity Protection|حماية من التسوس,Gum Care|عناية اللثة", "250 ml:.6,500 ml:1,1 L:1.8")
F("oral", "oral", 30, "{v}", "{v}", "Dental Floss Mint|خيط أسنان نعناع,Dental Floss Waxed|خيط أسنان مشمع,Interdental Brushes|فرش بين الأسنان,Toothpicks|أعواد أسنان,Whitening Strips|شرائط تبييض,Denture Cleaner|منظف أطقم", "1 pc:1,3 pcs:2.6,50 pcs:1.9")
F("skin", "skin", 90, "Face Wash {v}", "غسول وجه {v}", "Oily Skin|بشرة دهنية,Dry Skin|بشرة جافة,Sensitive|بشرة حساسة,Acne|حب الشباب,Brightening|تفتيح,Scrub|مقشر,Charcoal|فحم,Vitamin C|فيتامين سي,Aloe|ألوفيرا,Rose Water|ماء الورد", "100 ml:.7,150 ml:1,200 ml:1.3")
F("skin", "skin", 80, "Moisturizer {v}", "مرطب {v}", "Daily|يومي,Night|ليلي,Oily Skin|بشرة دهنية,Dry Skin|بشرة جافة,Vitamin C|فيتامين سي,Hyaluronic|هيالورونيك,Aloe|ألوفيرا,SPF 15|عامل حماية 15", "50 ml:.6,100 ml:1,200 ml:1.7")
F("skin", "skin", 160, "Sunscreen SPF {v}", "واقي شمس {v}", "15|15,30|30,50|50,50 Kids|50 للأطفال,50 Face|50 للوجه,100|100,Sport 50|رياضي 50", "50 ml:.7,100 ml:1,200 ml:1.8")
F("skin", "skin", 35, "{v} Lip Balm", "مرطب شفاه {v}", "Classic|كلاسيك,Strawberry|فراولة,Vanilla|فانيليا,Mint|نعناع,Cherry|كرز,Coconut|جوز الهند,SPF 15|بحماية 15,Honey|عسل", "1 pc:1,2 pcs:1.8")
F("skin", "skin", 55, "{v} Hand Cream", "كريم يدين {v}", "Classic|كلاسيك,Shea Butter|زبدة الشيا,Aloe|ألوفيرا,Rose|ورد,Almond|لوز,Intensive|مكثف,Vanilla|فانيليا", "50 ml:.6,100 ml:1,200 ml:1.6")
F("deo", "deo", 50, "{v} Roll-On Deodorant", "مزيل عرق رول {v}", "Fresh|فريش,Sport|رياضي,Sensitive|حساس,Powder|بودرة,Ocean|محيط,Musk|مسك,Aloe|ألوفيرا,Cotton|قطن,Men Black|رجالي بلاك,Oud|عود", "50 ml:1,2 pcs:1.8")
F("deo", "deo", 75, "{v} Deodorant Spray", "مزيل عرق بخاخ {v}", "Fresh|فريش,Sport|رياضي,Sensitive|حساس,Powder|بودرة,Ocean|محيط,Musk|مسك,Floral|زهور,Men Black|رجالي بلاك,Oud|عود,Vanilla|فانيليا", "150 ml:1,250 ml:1.5")
F("deo", "deo", 85, "{v} Stick Deodorant", "مزيل عرق ستيك {v}", "Fresh|فريش,Sport|رياضي,Sensitive|حساس,Powder|بودرة,Men Black|رجالي بلاك,Oud|عود", "40 g:.8,50 g:1,75 g:1.4")
F("hygiene", "hygiene", 28, "{v} Facial Tissues", "مناديل ورقية {v}", "Soft|ناعمة,Premium|فاخرة,Lotion|بالمرطب,Pocket|جيب,Family Box|علبة عائلية,Scented|معطرة", "100 sheets:.7,150 sheets:1,200 sheets:1.3,400 sheets:2.4")
F("hygiene", "hygiene", 25, "{v} Wet Wipes", "مناديل مبللة {v}", "Baby|للأطفال,Antibacterial|مضادة للبكتيريا,Makeup Remover|مزيل مكياج,Flushable|قابلة للتصريف,Sensitive|للبشرة الحساسة,Fragrance Free|بدون عطر,Aloe|ألوفيرا,Fresh|منعشة", "20 pcs:.6,60 pcs:1.4,100 pcs:2.2")
F("hygiene", "hygiene", 35, "{v} Sanitary Pads", "فوط صحية {v}", "Regular|عادية,Long|طويلة,Night|ليلية,Ultra Thin|رفيعة جداً,Super|سوبر,Maxi|ماكسي,Panty Liners|حمالات يومية", "10 pcs:.6,16 pcs:1,24 pcs:1.4")
F("hygiene", "hygiene", 130, "Baby Diapers Size {v}", "حفاضات أطفال مقاس {v}", "1 Newborn|1 حديثي الولادة,2 Mini|2 ميني,3 Midi|3 ميدي,4 Maxi|4 ماكسي,5 Junior|5 جونيور,6 XL|6 إكس إل,7 XXL|7 دبل إكس إل", "20 pcs:.6,40 pcs:1,80 pcs:1.9")
F("hygiene", "hygiene", 20, "{v}", "{v}", "Cotton Pads|قطن للوجه,Cotton Buds|أعواد قطن,Cotton Wool|قطن طبي,Face Sponges|إسفنج وجه,Shower Caps|غطاء رأس,Hair Ties|رباط شعر,Hand Sanitizer Gel|معقم يدين جل,Hand Sanitizer Spray|معقم يدين بخاخ", "50 pcs:1,100 pcs:1.8,200 pcs:3.2")
F("hygiene", "hygiene", 70, "{v} Shaving Foam", "رغوة حلاقة {v}", "Regular|عادية,Sensitive|حساسة,Mint|نعناع,Aloe|ألوفيرا,Sport|رياضي,Menthol|منثول", "200 ml:1,300 ml:1.4")
F("hygiene", "hygiene", 45, "{v} Razors", "شفرات حلاقة {v}", "2 Blade|2 نصل,3 Blade|3 نصل,Sensitive|حساسة,Women's|نسائية,Disposable Men|للاستعمال الواحد رجالي", "3 pcs:1,5 pcs:1.6,10 pcs:2.8")
F("hygiene", "hygiene", 60, "{v} Aftershave", "بعد الحلاقة {v}", "Classic|كلاسيك,Cool|منعش,Sensitive|حساس,Sport|رياضي,Oud|عود", "100 ml:1,200 ml:1.7")

# ------------------------------------------------------------------ HOME
SC = "Lavender|لافندر,Fresh|فريش,Lemon|ليمون,Floral|زهور,Ocean|محيط,Rose|ورد,Pine|صنوبر,Jasmine|ياسمين,Apple|تفاح,Vanilla|فانيليا"
F("laundry", "laundry", 85, "{v} Washing Powder", "مسحوق غسيل {v}", "Automatic|أوتوماتيك,Hand Wash|غسيل يدوي,Lavender|لافندر,Fresh|فريش,Color Care|للملابس الملونة,Baby|للأطفال,Sensitive|للبشرة الحساسة,Whitening|تبييض,Anti-Odor|ضد الروائح,Lemon|ليمون", "500 g:.55,1 kg:1,2 kg:1.9,3 kg:2.7,5 kg:4.3")
F("laundry", "laundry", 95, "{v} Liquid Detergent", "سائل غسيل {v}", "Automatic|أوتوماتيك,Hand Wash|غسيل يدوي,Color Care|للملابس الملونة,Baby|للأطفال,Sensitive|للبشرة الحساسة,Delicate|للأقمشة الناعمة,Anti-Odor|ضد الروائح,Dark Clothes|للملابس الداكنة", "1 L:1,2 L:1.9,3 L:2.7")
F("laundry", "laundry", 60, "Fabric Softener {v}", "منعم أقمشة {v}", SC, "750 ml:.7,1 L:1,2 L:1.8,3 L:2.5")
F("laundry", "laundry", 30, "{v} Bleach", "كلور {v}", "Regular|عادي,Lemon|ليمون,Pine|صنوبر,Color-Safe|للملابس الملونة,Thick|مركز,Floral|زهور", "1 L:1,2 L:1.8,4 L:3.2")
F("laundry", "laundry", 50, "{v}", "{v}", "Stain Remover Spray|مزيل بقع بخاخ,Stain Remover Powder|مزيل بقع بودرة,Laundry Starch|نشا غسيل,Fabric Perfume Beads|معطر أقمشة كريستال,Lint Roller|رول إزالة الوبر,Clothes Pegs|مشابك غسيل,Laundry Basket|سلة غسيل,Wool Detergent|منظف الصوف", "1 pc:1,2 pcs:1.8")
F("dish", "dish", 40, "Dish Soap {v}", "سائل غسيل أطباق {v}", "Lemon|ليمون,Apple|تفاح,Aloe|ألوفيرا,Antibacterial|مضاد للبكتيريا,Green Tea|شاي أخضر,Sensitive|للبشرة الحساسة,Orange|برتقال,Mint|نعناع,Chamomile|بابونج,Pomegranate|رمان", "500 ml:.7,750 ml:1,1.25 L:1.6,2 L:2.4")
F("dish", "dish", 120, "{v} Dishwasher Tablets", "أقراص غسالة أطباق {v}", "All-in-One|الكل في واحد,Lemon|ليمون,Power|قوة,Eco|إيكو,Fresh|فريش", "20 tablets:.6,40 tablets:1,60 tablets:1.4")
F("dish", "dish", 22, "{v} Sponges", "إسفنج {v}", "Regular|عادي,Heavy Duty|قوي,Non-Scratch|بدون خدش,Steel Wool|سلك,Microfibre|ميكروفايبر,Cellulose|سليلوز", "1 pc:.5,3 pcs:1,6 pcs:1.8")
F("clean", "clean", 45, "{v} Multi-Surface Cleaner", "منظف أسطح {v}", SC, "500 ml:.7,750 ml:1,1 L:1.3,2 L:2.3")
F("clean", "clean", 42, "{v} Floor Cleaner", "منظف أرضيات {v}", SC, "1 L:.8,1.5 L:1,2 L:1.5,3 L:2.1")
F("clean", "clean", 38, "{v}", "{v}", "Glass Cleaner|منظف زجاج,Kitchen Degreaser|مزيل دهون المطبخ,Bathroom Cleaner|منظف حمام,Toilet Cleaner Gel|منظف تواليت جل,Toilet Cleaner Pine|منظف تواليت صنوبر,Toilet Blocks|معطر تواليت,Drain Opener|مفتح مجاري,Limescale Remover|مزيل الترسبات,Disinfectant Pine|مطهر صنوبر,Disinfectant Lemon|مطهر ليمون,Oven Cleaner|منظف فرن,Carpet Cleaner|منظف سجاد,Furniture Polish|ملمع أثاث,Stainless Steel Cleaner|منظف ستانلس,Tile Cleaner|منظف سيراميك,Mold Remover|مزيل عفن", "500 ml:.7,750 ml:1,1 L:1.3,2 L:2.3")
F("paper", "paper", 55, "{v} Toilet Paper", "ورق تواليت {v}", "2-Ply|طبقتين,3-Ply|ثلاث طبقات,Scented|معطر,Premium|فاخر,Eco|إيكو,Soft|ناعم,Quilted|مبطن", "4 rolls:.5,8 rolls:1,12 rolls:1.5,24 rolls:2.8")
F("paper", "paper", 48, "{v} Kitchen Paper Towels", "مناديل مطبخ {v}", "Regular|عادية,Jumbo|جامبو,Strong|قوية,Eco|إيكو,Printed|مطبوعة", "2 rolls:1,4 rolls:1.9,6 rolls:2.7")
F("paper", "paper", 20, "{v} Napkins", "مناديل سفرة {v}", "White|أبيض,Printed|مطبوع,Dinner|عشاء,Cocktail|كوكتيل,Colored|ملون", "100 pcs:1,200 pcs:1.8,400 pcs:3.2")
F("paper", "paper", 45, "{v} Aluminum Foil", "ورق ألومنيوم {v}", "Standard|عادي,Heavy Duty|قوي,Wide|عريض,Non-Stick|غير لاصق", "10 m:.5,20 m:1,50 m:2.2")
F("paper", "paper", 38, "{v}", "{v}", "Cling Film|فيلم تغليف,Baking Paper|ورق زبدة,Freezer Bags|أكياس تجميد,Zipper Bags|أكياس سحاب,Sandwich Bags|أكياس ساندويتش,Food Containers|علب حفظ,Cake Liners|ورق كب كيك,Oven Bags|أكياس فرن", "10 m:.6,20 m:1,30 m:1.4")
F("paper", "paper", 30, "{v} Garbage Bags", "أكياس قمامة {v}", "Small|صغيرة,Medium|وسط,Large|كبيرة,Extra Large|كبيرة جداً,Scented|معطرة,Drawstring|بخيط,Heavy Duty|قوية,Eco|إيكو", "10 pcs:.6,20 pcs:1,30 pcs:1.4,50 pcs:2.2")
F("air", "air", 55, "Air Freshener Spray {v}", "معطر جو بخاخ {v}", SC, "300 ml:1,500 ml:1.5")
F("air", "air", 75, "{v}", "{v}", "Plug-in Refill Lavender|عبوة تبديل لافندر,Plug-in Refill Fresh|عبوة تبديل فريش,Plug-in Device|جهاز كهربائي,Gel Freshener|معطر جل,Car Freshener|معطر سيارة,Incense Oud|بخور عود,Incense Musk|بخور مسك,Scented Candle|شمعة معطرة,Reed Diffuser|معطر قصب", "1 pc:1,2 pcs:1.8,3 pcs:2.5")
F("air", "air", 75, "{v} Insecticide", "مبيد حشرات {v}", "Flying Insects|حشرات طائرة,Crawling Insects|حشرات زاحفة,Mosquito Spray|بعوض بخاخ,Mosquito Coils|لفائف بعوض,Mosquito Plug-in Refill|عبوة بعوض كهربائي,Ant Killer|مبيد نمل,Roach Gel|جل صراصير,Moth Balls|كرات النفتالين", "300 ml:1,500 ml:1.5,1 pc:.6")
F("misc", "misc", 45, "{v} Batteries", "بطاريات {v}", "AAA|AAA,AA|AA,C|C,D|D,9V|9 فولت,Button Cell|زر,Rechargeable AA|AA قابلة للشحن,Rechargeable AAA|AAA قابلة للشحن,Alkaline AA|AA قلوية,Alkaline AAA|AAA قلوية", "2 pcs:.6,4 pcs:1,8 pcs:1.9,12 pcs:2.7")
F("misc", "misc", 40, "{v} LED Bulb", "لمبة ليد {v}", "5W Warm|5 وات أصفر,5W Cool|5 وات أبيض,7W Warm|7 وات أصفر,7W Cool|7 وات أبيض,9W Warm|9 وات أصفر,9W Cool|9 وات أبيض,12W Warm|12 وات أصفر,12W Cool|12 وات أبيض,15W Day Light|15 وات ضوء النهار,20W Day Light|20 وات ضوء النهار", "1 pc:1,2 pcs:1.8,4 pcs:3.4")
F("misc", "misc", 32, "{v}", "{v}", "Paper Cups 4oz|أكواب ورقية 4 أوقية,Paper Cups 8oz|أكواب ورقية 8 أوقية,Paper Cups 12oz|أكواب ورقية 12 أوقية,Plastic Cups|أكواب بلاستيك,Paper Plates 7in|أطباق ورقية 7 بوصة,Paper Plates 9in|أطباق ورقية 9 بوصة,Plastic Forks|شوك بلاستيك,Plastic Spoons|معالق بلاستيك,Plastic Knives|سكاكين بلاستيك,Drinking Straws|شفاطات,Wooden Stirrers|محركات خشبية,Toothpicks|أعواد أسنان,Aluminum Trays|صواني ألومنيوم,Party Candles|شموع حفلات,Birthday Candles|شموع عيد ميلاد,Balloons|بالونات,Matches|كبريت,Lighters|ولاعات", "25 pcs:1,50 pcs:1.8,100 pcs:3.2")


# ------------------------------------------------------------------ expand
def build():
    rows, seen = [], set()
    for cat, sub, base, en_t, ar_t, variants, sizes in FAMILIES:
        for ven, var in variants:
            en = en_t.replace("{v}", ven).strip()
            ar = ar_t.replace("{v}", var).strip()
            f = 0.92 + (h(cat + en) % 25) / 100
            for unit, mult in sizes:
                key = (cat, en, unit)
                if key in seen:
                    continue
                seen.add(key)
                price = money_round(base * mult * f)
                rows.append({"cat": cat, "sub": sub, "en": en, "ar": ar, "price": price, "unit": unit,
                             "_h": h("|".join(key))})
    return rows


def finish(rows, target=5000):
    if len(rows) > target:  # drop deterministically, evenly across the catalogue
        rows = sorted(rows, key=lambda r: r["_h"])[:target]
        order = {}
    # stable presentation order: by category, subcategory, name
    cats = ["produce", "dairy", "bakery", "coffee", "drinks", "snacks", "pantry", "frozen", "care", "home"]
    rows.sort(key=lambda r: (cats.index(r["cat"]), r["sub"], r["en"], r["_h"]))
    for i, r in enumerate(rows, 1):
        r["id"] = f"p{i:05d}"
        k = r["_h"]
        r["rating"] = round(3.9 + (k % 11) / 10, 1)
        r["reviews"] = 12 + (k >> 8) % 470
        r["stock"] = (k >> 16) % 37 != 0
        r["old"] = float(round(r["price"] * (1.1 + ((k >> 24) % 26) / 100))) if (k >> 4) % 7 == 0 and r["price"] >= 12 else 0
        if r["old"] and r["old"] <= r["price"]:
            r["old"] = 0
    return rows


def demo_rows(target):
    return finish(build(), target)


if __name__ == "__main__":
    import sys
    target = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    rows = demo_rows(target)
    print("final:", len(rows), dict(Counter(r["cat"] for r in rows)))
    write_catalog(rows)
