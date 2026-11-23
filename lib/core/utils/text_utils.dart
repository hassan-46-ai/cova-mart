final _diacritics = RegExp('[\u064B-\u065F\u0670\u0640]');
final _alefForms = RegExp('[أإآ]');

/// Normalises Arabic/English text so search ignores diacritics, hamza forms
/// and ta-marbuta / alef-maqsura differences.
String normalizeSearch(String input) {
  return input
      .toLowerCase()
      .trim()
      .replaceAll(_diacritics, '')
      .replaceAll(_alefForms, 'ا')
      .replaceAll('ى', 'ي')
      .replaceAll('ة', 'ه');
}

/// First letter of a name, for avatars.
String initialOf(String name) {
  final t = name.trim();
  return t.isEmpty ? '?' : String.fromCharCode(t.runes.first).toUpperCase();
}
