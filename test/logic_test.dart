import 'package:cova_mart/core/utils/validators.dart';
import 'package:cova_mart/data/models/cart.dart';
import 'package:cova_mart/data/models/catalog.dart';
import 'package:cova_mart/data/models/product_query.dart';
import 'package:cova_mart/data/repositories/local_product_repository.dart';
import 'package:cova_mart/data/models/product.dart';
import 'package:flutter_test/flutter_test.dart';

Product _product(double price) => Product(
      id: 'p00001',
      categoryId: 'pantry',
      subId: 'rice',
      nameEn: 'Rice',
      nameAr: 'أرز',
      price: price,
      oldPrice: null,
      unitEn: '1 kg',
      rating: 4.5,
      reviews: 10,
      inStock: true,
    );

void main() {
  group('Validators', () {
    test('Egyptian phone numbers', () {
      expect(Validators.egyptPhone('01012345678'), isTrue);
      expect(Validators.egyptPhone('+201012345678'), isTrue);
      expect(Validators.egyptPhone('0212345678'), isFalse);
    });

    test('card number uses Luhn', () {
      expect(CardValidators.number('4242 4242 4242 4242'), isTrue);
      expect(CardValidators.number('4242 4242 4242 4241'), isFalse);
    });

    test('expiry must not be in the past', () {
      final now = DateTime(2026, 11, 20);
      expect(CardValidators.expiry('12/27', now), isTrue);
      expect(CardValidators.expiry('10/26', now), isFalse);
      expect(CardValidators.expiry('13/27', now), isFalse);
    });
  });

  group('CartSummary', () {
    test('promo COVA25 takes 25% and a small order pays delivery', () {
      final s = CartSummary.compute([CartLine(_product(100), 2)], 'cova25');
      expect(s.subtotal, 200);
      expect(s.discount, 50);
      expect(s.deliveryFee, 15);
      expect(s.total, 165);
    });

    test('big orders get free delivery and the discount is capped', () {
      final s = CartSummary.compute([CartLine(_product(100), 10)], 'COVA25');
      expect(s.discount, 100); // capped
      expect(s.deliveryFee, 0); // 900 left after discount
      expect(s.total, 900);
    });

    test('minimum order', () {
      expect(CartSummary.compute([CartLine(_product(20), 1)], null).meetsMinimum, isFalse);
      expect(CartSummary.compute([CartLine(_product(60), 1)], null).meetsMinimum, isTrue);
    });
  });

  group('Catalog', () {
    final catalog = Catalog.parse(
      '{"categories":[{"id":"pantry","nameEn":"Pantry","nameAr":"بقالة","subtitleEn":"","subtitleAr":"","tint":"F2EBD0",'
      '"icon":"pantry","descEn":"{n} is a staple.","descAr":"{n} أساسي.","storageEn":"","storageAr":"",'
      '"subs":[{"id":"rice","en":"Rice","ar":"أرز"}]}],'
      '"products":[["p00001","pantry","rice","Basmati Rice","أرز بسمتي",65,72,"1 kg",45,120,1],'
      '["p00002","pantry","rice","Egyptian Rice","أرز مصري",38,0,"500 g",41,30,0]]}',
    );

    test('parses compact rows', () {
      final p = catalog.product('p00001')!;
      expect(p.hasDiscount, isTrue);
      expect(p.rating, 4.5);
      expect(p.unit('ar'), '1 كجم');
      expect(catalog.product('p00002')!.inStock, isFalse);
    });

    test('search works in English and Arabic (ignores hamza/ta-marbuta forms)', () {
      expect(catalog.search('basmati').length, 1);
      expect(catalog.search('ارز').length, 2);
      expect(catalog.search('').isEmpty, isTrue);
    });

    test('description fills the category template', () {
      expect(catalog.describe(catalog.product('p00001')!, 'en'), 'Basmati Rice is a staple.');
    });
  });

  group('Paging', () {
    final catalog = Catalog.parse(
      '{"categories":[{"id":"pantry","nameEn":"Pantry","nameAr":"بقالة","subtitleEn":"","subtitleAr":"","tint":"F2EBD0",'
      '"icon":"pantry","descEn":"{n}","descAr":"{n}","storageEn":"","storageAr":"","subs":[{"id":"rice","en":"Rice","ar":"أرز"}]}],'
      '"products":[["p1","pantry","rice","Basmati Rice","أرز بسمتي",65,72,"1 kg",45,120,1],'
      '["p2","pantry","rice","Egyptian Rice","أرز مصري",38,0,"500 g",41,30,1],'
      '["p3","pantry","rice","Jasmine Rice","أرز ياسمين",50,0,"1 kg",42,10,1]]}',
    );
    final repo = LocalProductRepository(catalog);

    test('returns one page at a time with totals', () async {
      final first = await repo.products(const ProductQuery(category: 'pantry'), pageSize: 2);
      expect(first.items.length, 2);
      expect(first.total, 3);
      expect(first.totalPages, 2);
      final second = await repo.products(const ProductQuery(category: 'pantry'), page: 2, pageSize: 2);
      expect(second.items.length, 1);
      expect({...first.items.map((p) => p.id), ...second.items.map((p) => p.id)}.length, 3);
    });

    test('search is paged too, and byIds finds products', () async {
      final r = await repo.products(const ProductQuery(q: 'rice'), pageSize: 10);
      expect(r.total, 3);
      expect((await repo.byIds(['p1', 'nope'])).length, 1);
    });

    test('queries are value-equal (needed as provider keys)', () {
      expect(const ProductQuery(category: 'a', sub: 'b'), const ProductQuery(category: 'a', sub: 'b'));
      expect(const ProductQuery(category: 'a') == const ProductQuery(category: 'b'), isFalse);
    });

    test('product survives a JSON round trip (cart / favourites storage)', () {
      final p = catalog.product('p1')!;
      final again = Product.fromJson(p.toJson());
      expect(again.id, p.id);
      expect(again.price, 65);
      expect(again.oldPrice, 72);
      expect(again.inStock, isTrue);
    });
  });
}
