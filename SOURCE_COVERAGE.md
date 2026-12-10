# Source coverage check

Each source the brief named, what it lists, and whether Global Currency Sans renders it (all four weights, checked by shaping with HarfBuzz).

## GlyphView - All Unicode characters (Unicode 18.0): every currency sign

https://glyphview.com/all-characters

**66/66 rendered.** All covered ✅ Left out on purpose: ₠

`$ ¢ £ ¤ ¥ ֏ ؋ ߾ ߿ ৲ ৳ ৻ ૱ ௹ ฿ ៛ ₡ ₢ ₣ ₤ ₥ ₦ ₧ ₨ ₩ ₪ ₫ € ₭ ₮ ₯ ₰ ₱ ₲ ₳ ₴ ₵ ₶ ₷ ₸ ₹ ₺ ₻ ₼ ₽ ₾ ₿ ⃀ ⃁ ⃂ ⃃ ⃄ ꠸ ﷼ ﹩ ＄ ￠ ￡ ￥ ￦ 𑿝 𑿞 𑿟 𑿠 𞋿 𞲰`

## Wise - world currency symbols (every symbol in its tables)

https://wise.com/gb/blog/world-currency-symbols

**127/127 rendered.** All covered ✅

`€ L Br KM лв kn Kč kr ₾ ft Íkr CHF ден zł lei ₽ RSD ₺ ₴ £ $ ƒ B$ BZ$ Bs R$ CA$ CI$ ₡ CUC$ RD$ FK£ Q G$ G J$ C$ B/. ₲ S/. Sr$ TT$ $U Bs. ؋ ֏ դր ₼ .د.ب ლარი ع.د ﷼ ₪ ينار ك ل.ل £S AED ر.ع ر.ق SR FCFA CFA دج Kz P FBu CVE CF FC Fdj E£ Nkf D GH₵ FG KSh LD$ LD Ar K ₨ UM DH MT N$ ₦ R₣ Db Le Sh.So. R SS£ SDG TSh د.ت USh A$ ৳ Nu ៛ ¥ 元 Rp ₹ ₸ som ₭ MOP$ RM MRf ₮ Rs ₩ ₱ S$ NT$ TJS US$ ฿ m ₫ ₿ Ξ Ł ɱ XRP`

## W3Schools - Font Awesome currency icons (sign each icon draws; fa-money is a banknote picture)

https://www.w3schools.com/icons/fontawesome_icons_currency.asp

**10/10 rendered.** All covered ✅

`₿ € £ ₪ ₹ ¥ ₩ ₽ ₺ $`

## changecoin/currency-font (10 signs)

https://github.com/changecoin/currency-font

**9/9 rendered.** All covered ✅

`A$ ₿ C$ ¥ € £ ₹ ₽ $`

## type.today - Currency (signs discussed in the article)

https://type.today/en/journal/currency

**25/25 rendered.** All covered ✅

`$ ¢ £ ¤ ¥ ƒ ֏ ৳ ฿ ₤ ₩ ₪ € ₮ ₱ ₴ ₸ ₹ ₺ ₼ ₽ ₾ ₿ 圓 원`

## symbl.cc - Currency symbols collection

https://symbl.cc/en/collections/currency-symbols/

**49/49 rendered.** All covered ✅ Left out on purpose: ₠

`$ ¢ £ ¤ ¥ Ł ƒ ৲ ৳ ௹ ฿ ៛ ₡ ₢ ₣ ₤ ₥ ₦ ₧ ₨ ₩ ₪ ₫ € ₭ ₮ ₯ ₰ ₱ ₲ ₳ ₴ ₵ ₶ ₸ ₹ ₽ ₿ ℳ 元 円 圓 원 ﷼ ＄ ￠ ￡ ￥ ￦`

## Google Fonts Noto - every currency sign in the Noto source fonts

https://fonts.google.com/noto

**62/62 rendered.** All covered ✅ Left out on purpose: ₠

`$ ¢ £ ¤ ¥ ֏ ؋ ߾ ߿ ৲ ৳ ৻ ૱ ௹ ฿ ៛ ₡ ₢ ₣ ₤ ₥ ₦ ₧ ₨ ₩ ₪ ₫ € ₭ ₮ ₯ ₰ ₱ ₲ ₳ ₴ ₵ ₶ ₷ ₸ ₹ ₺ ₻ ₼ ₽ ₾ ₿ ⃀ ꠸ ﷼ ﹩ ＄ ￠ ￡ ￥ ￦ 𑿝 𑿞 𑿟 𑿠 𞋿 𞲰`

New signs not in any Noto font yet, drawn for this font: U+20C1 ⃁ Saudi riyal, U+20C2 ⃂ Rufiyaa, U+20C3 ⃃ UAE dirham, U+20C4 ⃄ Omani rial.

## abdulrysrr/new-dirham-symbol - UAE dirham

https://github.com/abdulrysrr/new-dirham-symbol

**1/1 rendered.** All covered ✅

`⃃`

That repository puts the dirham on `ê` (U+00EA) in its own font. Global Currency Sans puts it on its official code point U+20C3 UAE DIRHAM SIGN (Unicode 18.0), drawn as a sans in four weights, so `ê` stays a normal letter.
