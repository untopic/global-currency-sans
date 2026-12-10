#!/usr/bin/env bash
# Download the OFL source fonts into sources/
set -euo pipefail
cd "$(dirname "$0")/../sources"
B=https://raw.githubusercontent.com/google/fonts/main/ofl
while read -r dir file out; do
  curl -sSL -o "$out" "$B/$dir/$file"
done <<LIST
inter Inter%5Bopsz%2Cwght%5D.ttf Inter.ttf
notosans NotoSans%5Bwdth%2Cwght%5D.ttf Latin.ttf
notosanssymbols2 NotoSansSymbols2-Regular.ttf Symbols2.ttf
notosansarmenian NotoSansArmenian%5Bwdth%2Cwght%5D.ttf Armenian.ttf
notosansarabic NotoSansArabic%5Bwdth%2Cwght%5D.ttf Arabic.ttf
notosansbengali NotoSansBengali%5Bwdth%2Cwght%5D.ttf Bengali.ttf
notosansgujarati NotoSansGujarati%5Bwdth%2Cwght%5D.ttf Gujarati.ttf
notosanstamil NotoSansTamil%5Bwdth%2Cwght%5D.ttf Tamil.ttf
notosanstamilsupplement NotoSansTamilSupplement-Regular.ttf TamilSupp.ttf
notosansthai NotoSansThai%5Bwdth%2Cwght%5D.ttf Thai.ttf
notosansethiopic NotoSansEthiopic%5Bwdth%2Cwght%5D.ttf Ethiopic.ttf
notosansthaana NotoSansThaana%5Bwght%5D.ttf Thaana.ttf
notosanskhmer NotoSansKhmer%5Bwdth%2Cwght%5D.ttf Khmer.ttf
notosansnko NotoSansNKo-Regular.ttf NKo.ttf
notosanswancho NotoSansWancho-Regular.ttf Wancho.ttf
notosansindicsiyaqnumbers NotoSansIndicSiyaqNumbers-Regular.ttf Siyaq.ttf
notosansdevanagari NotoSansDevanagari%5Bwdth%2Cwght%5D.ttf Devanagari.ttf
notosanssinhala NotoSansSinhala%5Bwdth%2Cwght%5D.ttf Sinhala.ttf
notosansgeorgian NotoSansGeorgian%5Bwdth%2Cwght%5D.ttf Georgian.ttf
notosanshebrew NotoSansHebrew%5Bwdth%2Cwght%5D.ttf Hebrew.ttf
notosansjp NotoSansJP%5Bwght%5D.ttf JP.ttf
notosanskr NotoSansKR%5Bwght%5D.ttf KR.ttf
notosanssc NotoSansSC%5Bwght%5D.ttf SC.ttf
notosans OFL.txt OFL-Noto.txt
LIST
