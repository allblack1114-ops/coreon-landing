#!/usr/bin/env python3
"""
Build script for COREON HOLDINGS independent B2B Electrical & Instrumentation Catalog (/electrics/).
- Reads /home/user/workspace/coreon-landing/electrics/data/catalog.json (216 sanitized items)
- Generates /assets/catalog/electrics-pillar-card.webp (16:10 pillar thumbnail for homepage)
- Generates /electrics/index.html (catalog + instant search + 4-brand / 5-category filter + Quote Cart)
- Generates 216 static SEO product pages under /electrics/p/{code}.html
- Updates /sitemap.xml cleanly
"""
import html
import json
import os
import re
from datetime import date
from PIL import Image, ImageDraw, ImageFont

REPO = "/home/user/workspace/coreon-landing"
DATA_PATH = os.path.join(REPO, "electrics", "data", "catalog.json")
OUT_INDEX = os.path.join(REPO, "electrics", "index.html")
OUT_P_DIR = os.path.join(REPO, "electrics", "p")
SITEMAP_PATH = os.path.join(REPO, "sitemap.xml")
TODAY = date.today().isoformat()

BRANDS = ["LS일렉트릭", "HD현대일렉트릭", "대한센서", "WISE"]
CATEGORIES = [
    "차단기·보호기기",
    "전자접촉기·계전기",
    "수위·레벨센서",
    "압력·온도계장",
    "전력계측·전력량계",
]

with open(DATA_PATH, "r", encoding="utf-8") as f:
    CATALOG = json.load(f)

os.makedirs(OUT_P_DIR, exist_ok=True)


def build_pillar_card_image():
    """Create a sleek 1200x750 (16:10) dark-navy showcase card using 4 representative self-hosted WebP products."""
    picks = {}
    for b in BRANDS:
        for it in CATALOG:
            if it["brand"] == b:
                picks[b] = os.path.join(REPO, it["image"].lstrip("/"))
                break

    W, H = 1200, 750
    canvas = Image.new("RGB", (W, H), (8, 22, 41))
    draw = ImageDraw.Draw(canvas)
    # Subtle navy gradient background
    for y in range(H):
        t = y / H
        r = int(8 + (15 - 8) * t)
        g = int(22 + (51 - 22) * t)
        b_col = int(41 + (84 - 41) * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b_col))

    # Draw 4 crisp white rounded product tiles (2x2) with subtle mint accent border
    tile_w, tile_h = 240, 240
    gap = 26
    start_x = (W - (tile_w * 4 + gap * 3)) // 2
    start_y = 290

    # Try Korean font
    font_paths = [
        "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    font_path = next((p for p in font_paths if os.path.exists(p)), None)
    f_badge = ImageFont.truetype(font_path, 26) if font_path else ImageFont.load_default()
    f_title = ImageFont.truetype(font_path, 48) if font_path else ImageFont.load_default()
    f_sub = ImageFont.truetype(font_path, 26) if font_path else ImageFont.load_default()
    f_lbl = ImageFont.truetype(font_path, 22) if font_path else ImageFont.load_default()

    # Top header text inside card visual
    b_txt = "COREON ELECTRICS B2B"
    bb = draw.textbbox((0, 0), b_txt, font=f_badge)
    bw = bb[2] - bb[0]
    draw.rounded_rectangle([80, 56, 80 + bw + 44, 104], radius=10, fill=(17, 54, 78), outline=(94, 208, 196), width=2)
    draw.text((102, 66), b_txt, fill=(94, 208, 196), font=f_badge)
    draw.text((80, 122), "전기·계장 자재 B2B 카탈로그", fill=(255, 255, 255), font=f_title)
    draw.text((80, 192), "4대 제조사 정품 216개 모델군 · 법인 별도 견적 지원", fill=(191, 208, 224), font=f_sub)

    for idx, b in enumerate(BRANDS):
        tx = start_x + idx * (tile_w + gap)
        ty = start_y
        # White tile container
        draw.rounded_rectangle([tx, ty, tx + tile_w, ty + tile_h + 62], radius=18, fill=(255, 255, 255))
        im_p = picks.get(b)
        if im_p and os.path.exists(im_p):
            im = Image.open(im_p).convert("RGB").resize((tile_w - 28, tile_h - 28), Image.LANCZOS)
            canvas.paste(im, (tx + 14, ty + 14))
        # Brand label strip at bottom of tile
        draw.line([(tx + 16, ty + tile_h), (tx + tile_w - 16, ty + tile_h)], fill=(219, 230, 238), width=2)
        bbox = draw.textbbox((0, 0), b, font=f_lbl)
        tw = bbox[2] - bbox[0]
        draw.text((tx + (tile_w - tw) // 2, ty + tile_h + 18), b, fill=(10, 26, 47), font=f_lbl)

    out_path = os.path.join(REPO, "assets", "catalog", "electrics-pillar-card.webp")
    canvas.save(out_path, "WEBP", quality=88, method=4)
    print("Generated pillar card:", out_path, os.path.getsize(out_path), "bytes")


NAV_HTML = """<!--NAV127--><header class="header"><div class="w nav"><a class="brand" href="/"><img src="/assets/coreon-logo.png" alt="COREON 로고"><span>COREON<small>주식회사 코레온홀딩스</small></span></a><nav class="links" aria-label="COREON 주요 메뉴"><div class="dd"><button type="button" aria-haspopup="true">제품</button><div class="menu"><a href="/safety-ax/">COREON Safety AX<small>중대재해 예방 안전관리</small></a><a href="/estima-ax.html">COREON ESTIMA AX<small>4개 공종 공사견적 프로그램</small></a></div></div><div class="dd"><button type="button" aria-haspopup="true">서비스</button><div class="menu"><a href="/estima-pro-services.html">견적·적산 실무 지원<small>ESTIMA PRO SERVICES</small></a></div></div><div class="dd"><button type="button" aria-haspopup="true">자재공급</button><div class="menu"><a href="/electrics/" data-path="nav-electrics">전기·계장 자재 B2B<small>LS·HD현대·대한센서·WISE 216종 카탈로그</small></a><a href="/electrics/#quote" data-path="nav-electrics-quote">별도 견적 요청<small>현장 사양·수량별 법인 직거래 견적</small></a></div></div><div class="dd"><button type="button" aria-haspopup="true">스토어</button><div class="menu"><a href="/mall/" data-path="nav-mall">코레온몰<small>현장·매장·생활 공간 용품 스토어</small></a></div></div><div class="dd"><button type="button" aria-haspopup="true">회사</button><div class="menu"><a href="/company.html">회사소개<small>주식회사 코레온홀딩스</small></a><a href="/patents.html">기술·특허<small>등록특허와 기술</small></a><a href="/business-inquiry.html">문의·제안하기<small>무엇을 도와드릴까요?</small></a></div></div></nav><div class="actions"><button type="button" class="pill cart-open-btn" id="navCartBtn" aria-label="견적함 열기">견적함 <span class="cart-cnt" id="navCartCnt">0</span></button><a class="pill dark hide-s" href="/electrics/#quote" data-path="nav-elec-quote">견적 요청</a><details class="mm"><summary class="pill">메뉴</summary><div class="mmp"><p>제품</p><a href="/safety-ax/">COREON Safety AX</a><a href="/estima-ax.html">COREON ESTIMA AX</a><p>서비스</p><a href="/estima-pro-services.html">견적·적산 실무 지원</a><p>자재공급</p><a href="/electrics/">전기·계장 자재 B2B</a><a href="/electrics/#quote">별도 견적 요청</a><p>스토어</p><a href="/mall/">코레온몰</a><p>회사</p><a href="/company.html">회사소개</a><a href="/patents.html">기술·특허</a><a href="/business-inquiry.html">문의·제안하기</a><a class="lang" href="/en/">English</a></div></details></div></div></header><!--/NAV127-->"""

FOOTER_HTML = """<footer><div class="w">주식회사 코레온홀딩스(대표 이호원, 사업자등록번호 734-88-04053, 통신판매업 신고 제2026-영종구-0119호) · 인천광역시 영종구 영종대로 881, 205호(중산동, 리베라베리움) · 0507-1358-1482 · contact@coreon-global.com · <a href="/privacy.html">개인정보처리방침</a> · <a href="/safety-ax/">Safety AX</a> · <a href="/estima-ax.html">ESTIMA AX</a> · <a href="/estima-pro-services.html">견적·적산 실무 지원</a> · <a href="/electrics/" data-path="foot-electrics">전기·계장 자재 B2B</a> · <a href="/mall/" data-path="foot-mall">코레온몰</a> · <a href="/company.html">회사소개</a> · <a href="/business-inquiry.html">문의·제안하기</a> · <a href="https://pf.kakao.com/_DCnxfX/chat" target="_blank" rel="noopener" data-path="foot-kakao">카카오톡 채널</a> · <a href="https://www.youtube.com/channel/UC14cNLdM5qc009Hj7Zd4kbw" target="_blank" rel="noopener" data-path="foot-youtube">유튜브 채널</a></div></footer>"""

SHARED_CSS = """:root{--ink:#0A1A2F;--navy:#0C2440;--mint:#5ED0C4;--teal:#0B7F7A;--teal-d:#086661;--bg:#F4F7FA;--line:#DBE6EE;--muted:#4F6378;--safe:#1D4ED8}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:"Pretendard Variable",Pretendard,-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans KR","Apple SD Gothic Neo",sans-serif;background:var(--bg);color:var(--ink);line-height:1.65;word-break:keep-all;overflow-wrap:break-word}
a{color:var(--teal-d)}a:focus-visible,.btn:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid var(--mint);outline-offset:2px}
.w{width:min(1220px,calc(100% - 40px));margin:0 auto}
.header{position:sticky;top:0;z-index:30;background:rgba(255,255,255,.96);backdrop-filter:saturate(1.4) blur(10px);border-bottom:1px solid #E4EBF2}
.header .nav{display:flex;align-items:center;gap:20px;min-height:72px}
.brand{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink);font-weight:800;font-size:19px}.brand img{width:38px;height:38px;object-fit:contain}.brand small{display:block;font-size:11.5px;font-weight:600;color:var(--muted)}
.links{display:flex;align-self:stretch;align-items:stretch;gap:4px;font-size:15px;font-weight:600}.links a{color:#24384F;text-decoration:none}
.links .dd{position:relative;display:flex;align-items:center}
.links .dd>button{font:inherit;font-size:15px;font-weight:700;color:#24384F;background:none;border:0;padding:8px 12px;border-radius:8px;cursor:pointer}
.links .dd>button::after{content:"";display:inline-block;width:6px;height:6px;margin-left:7px;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:translateY(-3px) rotate(45deg)}
.links .dd:hover>button,.links .dd:focus-within>button{background:#EEF4F8}
.links .menu{display:none;position:absolute;top:100%;left:0;min-width:260px;background:#fff;border:1px solid var(--line);border-radius:12px;box-shadow:0 14px 34px rgba(10,26,47,.14);padding:8px;z-index:40}
.links .dd:hover .menu,.links .dd:focus-within .menu{display:block}
.links .menu a{display:block;padding:9px 12px;border-radius:8px;color:var(--ink);font-weight:700;font-size:15px}
.links .menu a:hover{background:#F1F6F9}.links .menu small{display:block;font-weight:500;font-size:12.5px;color:var(--muted)}
.actions{margin-left:auto;display:flex;gap:8px;align-items:center}
.pill{display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:8px 14px;border:1px solid #D5DFE8;border-radius:10px;background:#fff;color:var(--ink);font-weight:700;font-size:14px;text-decoration:none;cursor:pointer;font-family:inherit}
.pill.dark{background:var(--navy);color:#fff;border-color:var(--navy)}
.cart-cnt{display:inline-flex;align-items:center;justify-content:center;min-width:22px;height:22px;padding:0 6px;border-radius:999px;background:var(--teal);color:#fff;font-size:12px;font-weight:800}
.mm{display:none;position:relative}.mm>summary{list-style:none;cursor:pointer}.mm>summary::-webkit-details-marker{display:none}
.mmp{position:absolute;right:0;top:calc(100% + 10px);width:min(320px,calc(100vw - 24px));max-height:calc(100vh - 90px);overflow:auto;background:#fff;border:1px solid var(--line);border-radius:14px;box-shadow:0 16px 40px rgba(10,26,47,.18);padding:12px;z-index:50}
.mmp p{margin:10px 6px 4px;font-size:12.5px;font-weight:800;letter-spacing:.04em;color:var(--teal-d)}.mmp a{display:block;padding:10px;border-radius:8px;color:var(--ink);font-weight:700;text-decoration:none;font-size:15px}.mmp a:hover{background:#F1F6F9}.mmp .lang{border-top:1px solid var(--line);margin-top:8px;padding-top:12px}
@media(max-width:1100px){.links{display:none}.mm{display:block}}
@media(max-width:560px){.header .nav{min-height:62px;gap:10px}.brand{font-size:16px}.brand img{width:32px;height:32px}.brand small{display:none}.actions .pill{padding:7px 10px;font-size:13px}.hide-s{display:none!important}}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:42px;padding:9px 16px;border-radius:10px;font-weight:800;font-size:14.5px;text-decoration:none;border:1px solid transparent;cursor:pointer;font-family:inherit;transition:background .15s,border-color .15s}
.btn.p{background:var(--teal);color:#fff}.btn.p:hover{background:var(--teal-d)}
.btn.n{background:var(--navy);color:#fff}.btn.n:hover{background:#14365C}
.btn.g{background:#fff;color:var(--ink);border-color:#CFDAE4}.btn.g:hover{background:#F1F6F9}
footer{background:#0A1A2F;color:#9FB3C8;font-size:13px;padding:30px 0;line-height:1.8;margin-top:64px}footer a{color:#CFE0EC}
/* Floating Quote Drawer */
.drawer-bg{position:fixed;inset:0;background:rgba(10,26,47,.48);z-index:60;display:none}
.drawer-bg.open{display:block}
.drawer{position:fixed;top:0;right:0;bottom:0;width:min(460px,100vw);background:#fff;z-index:61;display:flex;flex-direction:column;transform:translateX(100%);transition:transform .22s ease;box-shadow:-12px 0 36px rgba(10,26,47,.22)}
.drawer.open{transform:translateX(0)}
.drawer-hd{display:flex;align-items:center;justify-content:space-between;padding:18px 20px;border-bottom:1px solid var(--line);background:var(--navy);color:#fff}
.drawer-hd h3{margin:0;font-size:18px}.drawer-hd button{background:none;border:1px solid rgba(255,255,255,.3);color:#fff;border-radius:8px;padding:5px 10px;cursor:pointer;font-weight:700}
.drawer-bd{flex:1;overflow:auto;padding:16px 20px}
.drawer-ft{padding:16px 20px;border-top:1px solid var(--line);background:#F8FAFC;display:flex;flex-direction:column;gap:8px}
.ci{display:flex;gap:12px;padding:12px 0;border-bottom:1px solid var(--line);align-items:flex-start}
.ci img{width:56px;height:56px;object-fit:contain;border:1px solid var(--line);border-radius:8px;background:#fff;flex:0 0 auto}
.ci-info{flex:1;min-width:0}.ci-brand{font-size:11.5px;font-weight:800;color:var(--teal-d)}.ci-name{font-size:13.5px;font-weight:700;line-height:1.4;margin:2px 0}.ci-opt{font-size:12px;color:var(--muted)}
.ci-ctrl{display:flex;align-items:center;gap:6px;margin-top:8px}
.ci-ctrl input{width:64px;padding:5px 8px;border:1px solid #CBD5E1;border-radius:6px;font-size:13px;font-weight:700;text-align:center}
.ci-del{margin-left:auto;background:none;border:0;color:#B91C1C;font-size:12.5px;font-weight:700;cursor:pointer}
.toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%) translateY(20px);background:#0A1A2F;color:#fff;padding:11px 18px;border-radius:10px;font-size:14px;font-weight:700;opacity:0;pointer-events:none;transition:opacity .2s,transform .2s;z-index:80;box-shadow:0 10px 26px rgba(10,26,47,.3)}
.toast.show{opacity:1;transform:translateX(-50%) translateY(0)}"""

DRAWER_HTML = """<div class="drawer-bg" id="drawerBg"></div>
<aside class="drawer" id="quoteDrawer" aria-label="B2B 견적함">
  <div class="drawer-hd"><h3>B2B 견적함 (<span id="drawerCnt">0</span>)</h3><button type="button" id="drawerClose">닫기</button></div>
  <div class="drawer-bd" id="drawerList"></div>
  <div class="drawer-ft">
    <a class="btn p" href="/electrics/#quote" id="drawerGoQuote">선택 품목으로 견적 요청서 작성</a>
    <div style="display:flex;gap:8px">
      <button type="button" class="btn g" style="flex:1" id="drawerCopy">품목 목록 복사</button>
      <button type="button" class="btn g" id="drawerClear">비우기</button>
    </div>
  </div>
</aside>
<div class="toast" id="toast"></div>"""

SHARED_CART_JS = """<script>
(function(){
  var KEY = 'coreon_electrics_quote_v1';
  function getCart(){ try{ return JSON.parse(localStorage.getItem(KEY)||'[]'); }catch(e){ return []; } }
  function saveCart(arr){ localStorage.setItem(KEY, JSON.stringify(arr)); renderCartUI(); }
  function showToast(msg){
    var t = document.getElementById('toast');
    if(!t) return;
    t.textContent = msg; t.classList.add('show');
    clearTimeout(window.__ct); window.__ct = setTimeout(function(){ t.classList.remove('show'); }, 2200);
  }
  function addToCart(item){
    var cart = getCart();
    var opt = item.option || '기본 규격 / 상담 시 협의';
    var found = cart.find(function(x){ return x.code === item.code && x.option === opt; });
    if(found){ found.qty = (Number(found.qty)||1) + (Number(item.qty)||1); }
    else { cart.push({ code:item.code, brand:item.brand, name:item.name, image:item.image, option:opt, qty:Number(item.qty)||1 }); }
    saveCart(cart);
    showToast('견적함에 담겼습니다: ' + item.code);
  }
  function formatCartText(cart){
    if(!cart.length) return '선택된 품목이 없습니다.';
    return cart.map(function(x, i){
      return (i+1) + '. [' + x.brand + '] ' + x.name + ' (코드: ' + x.code + ' / 규격: ' + x.option + ') - 수량 ' + x.qty + '개';
    }).join('\\n');
  }
  function renderCartUI(){
    var cart = getCart();
    var total = cart.reduce(function(s,x){ return s + (Number(x.qty)||1); }, 0);
    var nc = document.getElementById('navCartCnt'); if(nc) nc.textContent = cart.length;
    var dc = document.getElementById('drawerCnt'); if(dc) dc.textContent = cart.length + '종 · ' + total + '개';
    var dl = document.getElementById('drawerList');
    if(dl){
      if(!cart.length){
        dl.innerHTML = '<p style="color:#4F6378;font-size:14.5px;text-align:center;padding:36px 10px">견적함에 담긴 품목이 없습니다.<br>카탈로그에서 필요한 자재를 담아 한 번에 견적을 요청해 보세요.</p>';
      } else {
        dl.innerHTML = cart.map(function(x, idx){
          return '<div class="ci"><img src="'+x.image+'" alt="">'
            +'<div class="ci-info"><div class="ci-brand">'+x.brand+' · '+x.code+'</div>'
            +'<div class="ci-name">'+x.name+'</div>'
            +'<div class="ci-opt">규격: '+x.option+'</div>'
            +'<div class="ci-ctrl"><label style="font-size:12px;color:#4F6378">수량</label>'
            +'<input type="number" min="1" max="9999" value="'+x.qty+'" data-ci-qty="'+idx+'">'
            +'<button type="button" class="ci-del" data-ci-del="'+idx+'">삭제</button></div></div></div>';
        }).join('');
        dl.querySelectorAll('[data-ci-qty]').forEach(function(inp){
          inp.addEventListener('change', function(){
            var c = getCart(), i = Number(this.getAttribute('data-ci-qty'));
            if(c[i]){ c[i].qty = Math.max(1, Number(this.value)||1); saveCart(c); }
          });
        });
        dl.querySelectorAll('[data-ci-del]').forEach(function(btn){
          btn.addEventListener('click', function(){
            var c = getCart(), i = Number(this.getAttribute('data-ci-del'));
            c.splice(i, 1); saveCart(c);
          });
        });
      }
    }
    var qPreview = document.getElementById('quoteItemsPreview');
    if(qPreview){
      qPreview.value = cart.length ? formatCartText(cart) : '';
    }
  }
  function openDrawer(){
    var bg = document.getElementById('drawerBg'), dr = document.getElementById('quoteDrawer');
    if(bg) bg.classList.add('open'); if(dr) dr.classList.add('open');
  }
  function closeDrawer(){
    var bg = document.getElementById('drawerBg'), dr = document.getElementById('quoteDrawer');
    if(bg) bg.classList.remove('open'); if(dr) dr.classList.remove('open');
  }
  window.CoreonCart = { getCart:getCart, saveCart:saveCart, addToCart:addToCart, formatCartText:formatCartText, openDrawer:openDrawer, closeDrawer:closeDrawer, showToast:showToast };
  document.addEventListener('DOMContentLoaded', function(){
    renderCartUI();
    var nb = document.getElementById('navCartBtn'); if(nb) nb.addEventListener('click', openDrawer);
    var bg = document.getElementById('drawerBg'); if(bg) bg.addEventListener('click', closeDrawer);
    var cl = document.getElementById('drawerClose'); if(cl) cl.addEventListener('click', closeDrawer);
    var go = document.getElementById('drawerGoQuote'); if(go) go.addEventListener('click', closeDrawer);
    var cp = document.getElementById('drawerCopy');
    if(cp) cp.addEventListener('click', function(){
      var txt = formatCartText(getCart());
      if(navigator.clipboard) navigator.clipboard.writeText(txt).then(function(){ showToast('견적 품목 목록이 복사되었습니다.'); });
    });
    var clr = document.getElementById('drawerClear');
    if(clr) clr.addEventListener('click', function(){ saveCart([]); showToast('견적함을 비웠습니다.'); });
  });
})();
</script>"""


def build_catalog_index():
    brand_counts = {b: sum(1 for x in CATALOG if x["brand"] == b) for b in BRANDS}
    cat_counts = {c: sum(1 for x in CATALOG if x["category"] == c) for c in CATEGORIES}

    brand_btns = [f'<button type="button" class="fchip on" data-brand="ALL">전체 <span>{len(CATALOG)}</span></button>']
    for b in BRANDS:
        brand_btns.append(f'<button type="button" class="fchip" data-brand="{html.escape(b)}">{html.escape(b)} <span>{brand_counts[b]}</span></button>')

    cat_btns = [f'<button type="button" class="ctab on" data-cat="ALL">전체 공종 ({len(CATALOG)})</button>']
    for c in CATEGORIES:
        cat_btns.append(f'<button type="button" class="ctab" data-cat="{html.escape(c)}">{html.escape(c)} ({cat_counts[c]})</button>')

    ld_json = json.dumps({
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "코레온홀딩스 전기·계장 자재 B2B 카탈로그",
        "url": "https://www.coreon-global.com/electrics/",
        "description": "LS일렉트릭, HD현대일렉트릭, 대한센서, WISE 4대 제조사 216개 전기·계장 자재 모델군 카탈로그 및 법인 B2B 별도 견적 지원",
        "publisher": {
            "@type": "Organization",
            "name": "주식회사 코레온홀딩스",
            "url": "https://www.coreon-global.com/"
        }
    }, ensure_ascii=False)

    page = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<title>전기·계장 자재 B2B 카탈로그 | COREON HOLDINGS (LS일렉트릭 · HD현대일렉트릭 · 대한센서 · WISE)</title>
<meta name="description" content="주식회사 코레온홀딩스 전기·계장 자재 B2B 전문몰. LS일렉트릭, HD현대일렉트릭, 대한센서, WISE 정품 216개 모델군 카탈로그, 규격 검색, 견적함 및 법인 직거래 별도 견적을 지원합니다." />
<link rel="canonical" href="https://www.coreon-global.com/electrics/" />
<meta property="og:type" content="website" />
<meta property="og:title" content="전기·계장 자재 B2B 카탈로그 | COREON HOLDINGS" />
<meta property="og:description" content="LS일렉트릭 · HD현대일렉트릭 · 대한센서 · WISE 4대 제조사 정품 216개 모델군 B2B 카탈로그 및 별도 견적 문의" />
<meta property="og:url" content="https://www.coreon-global.com/electrics/" />
<meta property="og:image" content="https://www.coreon-global.com/assets/catalog/electrics-pillar-card.webp" />
<link rel="icon" href="/assets/coreon-logo.png" />
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css" />
<script type="application/ld+json">{ld_json}</script>
<style>
{SHARED_CSS}
.ehero{{background:linear-gradient(155deg,#081629 0%,#0C2440 58%,#10385A 100%);color:#fff;padding:56px 0 52px}}
.ebadge{{display:inline-block;font-size:12.5px;font-weight:800;letter-spacing:.06em;color:var(--mint);background:rgba(94,208,196,.12);border:1px solid rgba(94,208,196,.35);border-radius:8px;padding:5px 11px}}
.ehero h1{{font-size:clamp(28px,3.8vw,44px);line-height:1.22;letter-spacing:-.03em;margin:14px 0 12px;font-weight:800}}
.ehero p.lead{{color:#C9D6E4;font-size:16.5px;max-width:780px;margin:0 0 24px}}
.searchbox{{display:flex;gap:8px;max-width:740px;width:100%;background:#fff;padding:6px;border-radius:14px;box-shadow:0 16px 36px rgba(4,12,24,.28)}}
.searchbox input{{flex:1;min-width:0;width:100%;border:0;padding:12px 12px;font-size:15px;font-family:inherit;color:var(--ink);background:transparent}}
.searchbox input:focus{{outline:none}}
.searchbox button{{flex:0 0 auto;white-space:nowrap;padding:10px 18px;border-radius:10px;border:0;background:var(--teal);color:#fff;font-weight:800;font-size:14.5px;cursor:pointer;font-family:inherit}}
.searchbox button:hover{{background:var(--teal-d)}}
.kpibar{{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}}
.kpi{{font-size:13px;font-weight:700;color:#DCE8F2;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16);padding:6px 12px;border-radius:999px}}
.filter-wrap{{background:#fff;border-bottom:1px solid var(--line);padding:18px 0}}
.fchips{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px}}
.fchip{{display:inline-flex;align-items:center;gap:6px;padding:8px 14px;border-radius:999px;border:1px solid #CBD5E1;background:#fff;color:var(--ink);font-size:14px;font-weight:800;cursor:pointer;font-family:inherit}}
.fchip span{{font-size:12px;font-weight:700;color:var(--muted);background:#F1F5F9;padding:1px 7px;border-radius:999px}}
.fchip.on{{background:var(--navy);color:#fff;border-color:var(--navy)}}
.fchip.on span{{background:rgba(255,255,255,.18);color:#fff}}
.ctabs{{display:flex;flex-wrap:wrap;gap:6px}}
.ctab{{padding:7px 13px;border-radius:8px;border:1px solid var(--line);background:#F8FAFC;color:#24384F;font-size:13.5px;font-weight:700;cursor:pointer;font-family:inherit}}
.ctab.on{{background:#E6F6F4;color:var(--teal-d);border-color:#93D8D0}}
.bar-meta{{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;margin:24px 0 16px}}
.bar-meta .cnt{{font-size:15px;font-weight:700;color:#24384F}}
.pgrid{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}}
@media(max-width:1080px){{.pgrid{{grid-template-columns:repeat(3,minmax(0,1fr))}}}}
@media(max-width:760px){{.pgrid{{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}}}
@media(max-width:480px){{.pgrid{{grid-template-columns:1fr}}}}
.pcard{{display:flex;flex-direction:column;background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;transition:box-shadow .16s,transform .16s}}
.pcard:hover{{box-shadow:0 12px 28px rgba(10,26,47,.1);transform:translateY(-2px)}}
.pimg{{display:block;aspect-ratio:1/1;background:#fff;padding:14px;border-bottom:1px solid #EEF3F7}}
.pimg img{{width:100%;height:100%;object-fit:contain;display:block}}
.pbd{{display:flex;flex-direction:column;flex:1;padding:14px}}
.pmeta{{display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:6px}}
.pbrand{{font-size:11.5px;font-weight:800;color:var(--teal-d);background:#E6F6F4;padding:2px 8px;border-radius:5px}}
.pcode{{font-size:11.5px;font-weight:700;color:var(--muted);font-variant-numeric:tabular-nums}}
.ptitle{{font-size:14.5px;font-weight:800;line-height:1.42;color:var(--ink);text-decoration:none;margin:0 0 6px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.ptitle:hover{{color:var(--teal-d)}}
.pspec{{font-size:12.5px;color:var(--muted);margin:0 0 12px;line-height:1.45}}
.pprice{{margin-top:auto;padding-top:10px;border-top:1px dashed #E2E8F0;display:flex;align-items:center;justify-content:space-between;margin-bottom:10px}}
.pprice b{{font-size:14px;color:var(--navy)}}.pprice span{{font-size:11.5px;color:var(--muted)}}
.pacts{{display:grid;grid-template-columns:1fr 1fr;gap:6px}}
.pacts .btn{{min-height:36px;padding:6px 8px;font-size:13px;border-radius:8px}}
.more-wrap{{text-align:center;margin:28px 0 8px}}
.proc-grid{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-top:20px}}
@media(max-width:900px){{.proc-grid{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media(max-width:520px){{.proc-grid{{grid-template-columns:1fr}}}}
.pbox{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:20px}}.pbox b{{display:block;font-size:16px;margin:6px 0}}.pbox p{{margin:0;font-size:14px;color:var(--muted)}}
.pstep{{display:inline-block;font-size:12px;font-weight:800;color:var(--teal-d);background:#E6F6F4;padding:2px 8px;border-radius:6px}}
.quote-sec{{background:#fff;border:1px solid var(--line);border-radius:18px;padding:28px;margin-top:44px;box-shadow:0 12px 30px rgba(10,26,47,.05)}}
.qgrid{{display:grid;grid-template-columns:1.1fr 0.9fr;gap:24px}}
@media(max-width:860px){{.qgrid{{grid-template-columns:1fr}}}}
.fgroup{{margin-bottom:12px}}.fgroup label{{display:block;font-size:13.5px;font-weight:700;margin-bottom:5px;color:#24384F}}
.fgroup input,.fgroup textarea{{width:100%;padding:10px 12px;border:1px solid #CBD5E1;border-radius:10px;font-family:inherit;font-size:14.5px;color:var(--ink)}}
.fgroup textarea{{min-height:110px;resize:vertical}}
.frow2{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
@media(max-width:520px){{.frow2{{grid-template-columns:1fr}}}}
.direct-card{{background:#0C2440;color:#fff;border-radius:14px;padding:22px;display:flex;flex-direction:column;gap:12px}}
.direct-card h3{{margin:0;font-size:19px}}.direct-card p{{margin:0;color:#C9D6E4;font-size:14.5px}}
.direct-item{{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);border-radius:10px;padding:12px 14px}}
.direct-item small{{display:block;color:var(--mint);font-weight:700;font-size:12px}}.direct-item b{{font-size:16px}}
</style>
</head>
<body>
{NAV_HTML}

<main>
<section class="ehero">
  <div class="w">
    <span class="ebadge">COREON ELECTRICS · B2B MATERIAL SUPPLY</span>
    <h1>전기·계장 자재 B2B 전문 카탈로그</h1>
    <p class="lead">LS일렉트릭, HD현대일렉트릭, 대한센서, WISE 정품 자재 216개 모델군을 규격별로 검색하고 견적함에 담아 한 번에 법인 별도 견적을 요청하실 수 있습니다.</p>
    <form class="searchbox" id="searchForm" role="search">
      <input type="search" id="searchInput" placeholder="모델명, 규격, 품목 검색 (예: MC-32a, ABL 804c, GIMAC-B, P252, DLC-4U, 250A)" aria-label="전기·계장 자재 검색" />
      <button type="submit">검색</button>
    </form>
    <div class="kpibar">
      <span class="kpi">4대 제조사 정품 공급</span>
      <span class="kpi">216개 모델군 · 1,000+ 규격</span>
      <span class="kpi">법인 직거래 · 전자세금계산서</span>
      <span class="kpi">납기·시험성적서·현장 직배송 협의</span>
    </div>
  </div>
</section>

<section class="filter-wrap" aria-label="브랜드 및 공종 필터">
  <div class="w">
    <div class="fchips" id="brandChips">{"".join(brand_btns)}</div>
    <div class="ctabs" id="catTabs">{"".join(cat_btns)}</div>
  </div>
</section>

<section class="w" aria-label="자재 카탈로그 목록">
  <div class="bar-meta">
    <div class="cnt" id="resultCount">총 {len(CATALOG)}개 모델군 표시</div>
    <div style="display:flex;gap:8px;align-items:center">
      <button type="button" class="btn g" id="resetFilter" style="min-height:36px;padding:6px 12px;font-size:13px">필터 초기화</button>
      <a class="btn n" href="#quote" style="min-height:36px;padding:6px 12px;font-size:13px">별도 견적 바로가기</a>
    </div>
  </div>
  <div class="pgrid" id="productGrid"></div>
  <div class="more-wrap" id="moreWrap"><button type="button" class="btn g" id="loadMoreBtn">더 보기</button></div>
</section>

<section class="w" style="margin-top:52px">
  <h2 style="font-size:24px;margin:0 0 6px;letter-spacing:-.02em">B2B 발주 및 납품 진행 절차</h2>
  <p style="margin:0;color:var(--muted);font-size:15px">20년 전기공사 현장 실무 경험을 바탕으로 도면 사양 검토부터 납품·세금계산서 발행까지 지원합니다.</p>
  <div class="proc-grid">
    <div class="pbox"><span class="pstep">STEP 01</span><b>품목 탐색 · 견적함 담기</b><p>카탈로그에서 필요한 모델과 규격을 담아 한 번에 목록을 구성합니다. 미등록 규격도 텍스트로 함께 요청할 수 있습니다.</p></div>
    <div class="pbox"><span class="pstep">STEP 02</span><b>공식 견적서 발송</b><p>수량·현장 납기 조건을 확인한 뒤 주식회사 코레온홀딩스 명의의 법인 공식 견적서를 회신드립니다.</p></div>
    <div class="pbox"><span class="pstep">STEP 03</span><b>발주 확정 · 출고 진행</b><p>발주서 접수 후 제조사 정품 출고 일정을 안내하며, 필요 시 시험성적서·카탈로그 등 기술 자료를 함께 제공합니다.</p></div>
    <div class="pbox"><span class="pstep">STEP 04</span><b>현장 납품 · 세금계산서</b><p>현장·공장·물류창고 직배송 및 전자세금계산서 발행 등 기업 거래 기준에 맞춰 정산합니다.</p></div>
  </div>
</section>

<section class="w" id="quote">
  <div class="quote-sec">
    <h2 style="font-size:26px;margin:0 0 6px;letter-spacing:-.02em">전기·계장 자재 별도 견적 요청</h2>
    <p style="margin:0 0 22px;color:var(--muted);font-size:15px">견적함에 담은 품목이 아래에 자동으로 채워집니다. 도면·BOM 목록이 있으신 경우 이메일로 첨부해 주시면 빠르게 회신드립니다.</p>
    <div class="qgrid">
      <form id="quoteForm">
        <div class="frow2">
          <div class="fgroup"><label for="qCompany">회사명 / 현장명 *</label><input type="text" id="qCompany" required placeholder="예: OO전기공사 / 평택 공장 증설 현장"></div>
          <div class="fgroup"><label for="qPerson">담당자 성함 · 직급 *</label><input type="text" id="qPerson" required placeholder="예: 홍길동 과장"></div>
        </div>
        <div class="frow2">
          <div class="fgroup"><label for="qContact">연락처 / 이메일 *</label><input type="text" id="qContact" required placeholder="예: 010-0000-0000 / email@company.co.kr"></div>
          <div class="fgroup"><label for="qDue">희망 납기일 (선택)</label><input type="text" id="qDue" placeholder="예: 12월 중순 / 긴급 납품"></div>
        </div>
        <div class="fgroup">
          <label for="quoteItemsPreview">견적 요청 품목 (견적함 자동 연동 · 직접 수정/추가 가능)</label>
          <textarea id="quoteItemsPreview" placeholder="카탈로그에서 '견적함 담기'를 누르시거나, 필요하신 모델명·정격·수량을 직접 입력해 주세요."></textarea>
        </div>
        <div class="fgroup">
          <label for="qNote">추가 요청사항 (성적서 필요 여부, 배송지 등)</label>
          <input type="text" id="qNote" placeholder="예: 시험성적서 동봉 요청, 경기도 화성 현장 직배송">
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:14px">
          <button type="submit" class="btn p">공식 견적 요청 메일 작성</button>
          <button type="button" class="btn g" id="copyQuoteBtn">요청서 텍스트 복사</button>
        </div>
      </form>
      <div class="direct-card">
        <h3>빠른 법인 상담 창구</h3>
        <p>대량 물량, 도면 일괄 견적(BOM), 카탈로그 미등록 특수 규격은 아래 직통 창구로 바로 문의하실 수 있습니다.</p>
        <div class="direct-item"><small>견적 전용 이메일 (도면·BOM 엑셀 첨부)</small><b>contact@coreon-global.com</b></div>
        <div class="direct-item"><small>대표 전화 (평일 09:00 ~ 18:00)</small><b>0507-1358-1482</b></div>
        <div class="direct-item"><small>카카오톡 1:1 실시간 자재 상담</small><b style="font-size:14.5px">코레온홀딩스 공식 채널</b></div>
        <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:auto;padding-top:6px">
          <a class="btn p" href="https://pf.kakao.com/_DCnxfX/chat" target="_blank" rel="noopener" style="flex:1">카카오톡 채널 상담</a>
          <a class="btn g" href="tel:0507-1358-1482" style="flex:1">전화 연결</a>
        </div>
      </div>
    </div>
  </div>
</section>
</main>

{FOOTER_HTML}
{DRAWER_HTML}
<script src="/assets/site-visit.js" defer></script>
{SHARED_CART_JS}
<script>
(function(){{
  var ITEMS = [];
  var state = {{ brand:'ALL', cat:'ALL', q:'', limit:24 }};

  function esc(s){{ return String(s||'').replace(/[&<>"']/g, function(m){{ return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[m]; }}); }}

  function filtered(){{
    var q = state.q.trim().toLowerCase();
    return ITEMS.filter(function(it){{
      if(state.brand !== 'ALL' && it.brand !== state.brand) return false;
      if(state.cat !== 'ALL' && it.category !== state.cat) return false;
      if(q){{
        var hay = (it.code + ' ' + it.brand + ' ' + it.category + ' ' + it.name + ' ' + it.model + ' ' + (it.options||[]).join(' ') + ' ' + (it.tags||[]).join(' ')).toLowerCase();
        var terms = q.split(/\\s+/);
        for(var i=0;i<terms.length;i++){{ if(hay.indexOf(terms[i]) === -1) return false; }}
      }}
      return true;
    }});
  }}

  function render(){{
    var list = filtered();
    var cntEl = document.getElementById('resultCount');
    cntEl.textContent = '검색 결과 ' + list.length + '개 모델군 (전체 ' + ITEMS.length + '종)';
    var grid = document.getElementById('productGrid');
    var slice = list.slice(0, state.limit);
    if(!slice.length){{
      grid.innerHTML = '<div style="grid-column:1/-1;background:#fff;border:1px solid #DBE6EE;border-radius:14px;padding:44px 20px;text-align:center"><p style="font-size:16px;font-weight:700;margin:0 0 8px">일치하는 모델이 없습니다.</p><p style="color:#4F6378;margin:0 0 16px;font-size:14.5px">카탈로그에 보이지 않는 특수 규격도 아래 별도 견적 요청으로 공급 가능합니다.</p><a class="btn p" href="#quote">미등록 규격 별도 견적 요청</a></div>';
    }} else {{
      grid.innerHTML = slice.map(function(it){{
        var optTxt = (it.options && it.options.length) ? ('선택 규격 ' + it.options.length + '종') : '표준 단일 규격';
        return '<article class="pcard">'
          +'<a class="pimg" href="/electrics/p/'+encodeURIComponent(it.code)+'.html"><img src="'+esc(it.image)+'" alt="'+esc(it.name)+'" loading="lazy" width="300" height="300"></a>'
          +'<div class="pbd">'
          +'<div class="pmeta"><span class="pbrand">'+esc(it.brand)+'</span><span class="pcode">'+esc(it.code)+'</span></div>'
          +'<a class="ptitle" href="/electrics/p/'+encodeURIComponent(it.code)+'.html">'+esc(it.name)+'</a>'
          +'<p class="pspec">'+esc(it.category)+' · '+optTxt+'</p>'
          +'<div class="pprice"><b>별도 견적 문의</b><span>법인 직거래</span></div>'
          +'<div class="pacts">'
          +'<button type="button" class="btn p" data-add="'+esc(it.code)+'">견적함 담기</button>'
          +'<a class="btn g" href="/electrics/p/'+encodeURIComponent(it.code)+'.html">상세·규격</a>'
          +'</div></div></article>';
      }}).join('');
    }}
    var mw = document.getElementById('moreWrap');
    var mb = document.getElementById('loadMoreBtn');
    if(list.length > state.limit){{
      mw.style.display = 'block';
      mb.textContent = '더 보기 (' + slice.length + ' / ' + list.length + ')';
    }} else {{
      mw.style.display = 'none';
    }}
  }}

  document.getElementById('productGrid').addEventListener('click', function(e){{
    var btn = e.target.closest('[data-add]');
    if(!btn) return;
    var code = btn.getAttribute('data-add');
    var it = ITEMS.find(function(x){{ return x.code === code; }});
    if(it && window.CoreonCart){{
      window.CoreonCart.addToCart({{ code:it.code, brand:it.brand, name:it.name, image:it.image, option:(it.options&&it.options.length)?'규격 추후 협의 ('+it.options.length+'종 중 선택)':'표준 규격', qty:1 }});
    }}
  }});

  document.getElementById('brandChips').addEventListener('click', function(e){{
    var b = e.target.closest('[data-brand]'); if(!b) return;
    document.querySelectorAll('#brandChips .fchip').forEach(function(el){{ el.classList.remove('on'); }});
    b.classList.add('on');
    state.brand = b.getAttribute('data-brand');
    state.limit = 24;
    render();
  }});

  document.getElementById('catTabs').addEventListener('click', function(e){{
    var c = e.target.closest('[data-cat]'); if(!c) return;
    document.querySelectorAll('#catTabs .ctab').forEach(function(el){{ el.classList.remove('on'); }});
    c.classList.add('on');
    state.cat = c.getAttribute('data-cat');
    state.limit = 24;
    render();
  }});

  document.getElementById('searchForm').addEventListener('submit', function(e){{
    e.preventDefault();
    state.q = document.getElementById('searchInput').value;
    state.limit = 24;
    render();
  }});
  document.getElementById('searchInput').addEventListener('input', function(){{
    state.q = this.value;
    state.limit = 24;
    render();
  }});
  document.getElementById('resetFilter').addEventListener('click', function(){{
    state = {{ brand:'ALL', cat:'ALL', q:'', limit:24 }};
    document.getElementById('searchInput').value = '';
    document.querySelectorAll('#brandChips .fchip').forEach(function(el, i){{ el.classList.toggle('on', i===0); }});
    document.querySelectorAll('#catTabs .ctab').forEach(function(el, i){{ el.classList.toggle('on', i===0); }});
    render();
  }});
  document.getElementById('loadMoreBtn').addEventListener('click', function(){{
    state.limit += 24;
    render();
  }});

  function buildInquiryBody(){{
    var co = document.getElementById('qCompany').value.trim();
    var pe = document.getElementById('qPerson').value.trim();
    var ct = document.getElementById('qContact').value.trim();
    var du = document.getElementById('qDue').value.trim();
    var it = document.getElementById('quoteItemsPreview').value.trim();
    var nt = document.getElementById('qNote').value.trim();
    return '[코레온 전기·계장 자재 B2B 견적 요청]\\n'
      + '회사/현장명: ' + (co||'-') + '\\n'
      + '담당자: ' + (pe||'-') + '\\n'
      + '연락처/이메일: ' + (ct||'-') + '\\n'
      + '희망 납기: ' + (du||'협의') + '\\n\\n'
      + '[요청 품목]\\n' + (it||'미기재') + '\\n\\n'
      + '[추가 요청사항]\\n' + (nt||'없음');
  }}

  document.getElementById('quoteForm').addEventListener('submit', function(e){{
    e.preventDefault();
    var co = document.getElementById('qCompany').value.trim();
    var subj = '[B2B 견적 요청] ' + (co || '전기·계장 자재 문의');
    var body = buildInquiryBody();
    window.location.href = 'mailto:contact@coreon-global.com?subject=' + encodeURIComponent(subj) + '&body=' + encodeURIComponent(body);
  }});
  document.getElementById('copyQuoteBtn').addEventListener('click', function(){{
    var txt = buildInquiryBody();
    if(navigator.clipboard) navigator.clipboard.writeText(txt).then(function(){{ window.CoreonCart.showToast('견적 요청서 내용이 복사되었습니다.'); }});
  }});

  fetch('/electrics/data/catalog.json')
    .then(function(r){{ return r.json(); }})
    .then(function(data){{
      ITEMS = data;
      // Support ?brand=... or ?q=...
      var sp = new URLSearchParams(window.location.search);
      if(sp.get('brand')){{
        var bBtn = document.querySelector('#brandChips [data-brand="'+sp.get('brand')+'"]');
        if(bBtn){{ bBtn.click(); return; }}
      }}
      if(sp.get('q')){{
        state.q = sp.get('q');
        document.getElementById('searchInput').value = state.q;
      }}
      render();
    }});
}})();
</script>
</body>
</html>"""

    with open(OUT_INDEX, "w", encoding="utf-8") as f:
        f.write(page)
    print("Generated:", OUT_INDEX)


def build_product_pages():
    by_brand_cat = {}
    for it in CATALOG:
        by_brand_cat.setdefault((it["brand"], it["category"]), []).append(it)

    for it in CATALOG:
        code = it["code"]
        store_btn = (f'        <a class="btn store" href="{html.escape(it["smartstoreUrl"])}" target="_blank" rel="noopener" style="min-height:44px">코레온몰 단품 구매 ↗</a>\n' if it.get("smartstoreUrl") else "")
        brand = it["brand"]
        cat = it["category"]
        name = it["name"]
        model = it["model"]
        img = it["image"]
        opts = it.get("options", [])
        tags = it.get("tags", [])

        # Related items (up to 4 from same brand+cat, fallback same brand)
        rel = [x for x in by_brand_cat.get((brand, cat), []) if x["code"] != code][:4]
        if len(rel) < 4:
            for x in CATALOG:
                if x["brand"] == brand and x["code"] != code and x not in rel:
                    rel.append(x)
                    if len(rel) >= 4:
                        break

        opt_section = ""
        if opts:
            chips = "".join(
                f'<button type="button" class="ochip{" on" if i==0 else ""}" data-opt="{html.escape(o)}">{html.escape(o)}</button>'
                for i, o in enumerate(opts)
            )
            opt_section = f"""<div class="opt-box">
              <div class="opt-hd">선택 가능 규격 ({len(opts)}종) · 클릭하여 견적함에 담을 규격을 선택하세요</div>
              <div class="ochips" id="optChips">{chips}</div>
            </div>"""
        else:
            opt_section = """<div class="opt-box">
              <div class="opt-hd">표준 단일 규격</div>
              <p style="margin:0;font-size:14px;color:#4F6378">현장 전압·배선·옵션 사양에 따라 별도 견적 상담 시 맞춤 구성이 가능합니다.</p>
            </div>"""

        rel_html = "".join(
            f'<a class="rcard" href="/electrics/p/{html.escape(r["code"])}.html">'
            f'<img src="{html.escape(r["image"])}" alt="{html.escape(r["name"])}" loading="lazy">'
            f'<div><small>{html.escape(r["brand"])} · {html.escape(r["code"])}</small><b>{html.escape(r["name"])}</b></div></a>'
            for r in rel
        )

        ld_prod = json.dumps({
            "@context": "https://schema.org",
            "@type": "Product",
            "name": name,
            "sku": code,
            "mpn": model,
            "brand": {"@type": "Brand", "name": brand},
            "category": cat,
            "image": f"https://www.coreon-global.com{img}",
            "description": it["summary"],
            "url": f"https://www.coreon-global.com/electrics/p/{code}.html",
        }, ensure_ascii=False)

        safe_item_json = json.dumps({
            "code": code,
            "brand": brand,
            "name": name,
            "image": img,
            "defaultOpt": opts[0] if opts else "표준 규격",
        }, ensure_ascii=False)

        phtml = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<title>{html.escape(name)} ({html.escape(code)}) | 코레온 전기·계장 자재 B2B</title>
<meta name="description" content="{html.escape(it['summary'])}. 주식회사 코레온홀딩스 법인 B2B 별도 견적·납기·시험성적서 지원." />
<link rel="canonical" href="https://www.coreon-global.com/electrics/p/{html.escape(code)}.html" />
<meta property="og:type" content="product" />
<meta property="og:title" content="{html.escape(name)} | COREON ELECTRICS B2B" />
<meta property="og:description" content="{html.escape(it['summary'])}" />
<meta property="og:image" content="https://www.coreon-global.com{html.escape(img)}" />
<link rel="icon" href="/assets/coreon-logo.png" />
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css" />
<script type="application/ld+json">{ld_prod}</script>
<style>
{SHARED_CSS}
.crumb{{font-size:13.5px;color:var(--muted);padding:20px 0 14px;display:flex;flex-wrap:wrap;gap:6px;align-items:center}}
.crumb a{{color:var(--muted);text-decoration:none}}.crumb a:hover{{color:var(--teal-d)}}
.pdetail{{display:grid;grid-template-columns:minmax(0,460px) minmax(0,1fr);gap:36px;background:#fff;border:1px solid var(--line);border-radius:18px;padding:28px}}
@media(max-width:900px){{.pdetail{{grid-template-columns:1fr;gap:22px;padding:20px}}}}
.pphoto{{aspect-ratio:1/1;background:#fff;border:1px solid #EEF3F7;border-radius:14px;padding:20px;display:grid;place-items:center}}
.pphoto img{{width:100%;height:100%;object-fit:contain;display:block}}
.ptags{{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}}
.tbrand{{font-size:12.5px;font-weight:800;color:var(--teal-d);background:#E6F6F4;padding:4px 10px;border-radius:6px}}
.tcat{{font-size:12.5px;font-weight:700;color:#24384F;background:#EEF3F7;padding:4px 10px;border-radius:6px}}
.pinfo h1{{font-size:clamp(22px,2.5vw,28px);line-height:1.32;letter-spacing:-.02em;margin:0 0 10px}}
.pcode-line{{font-size:13.5px;color:var(--muted);margin:0 0 18px}}
.spec-tbl{{width:100%;border-collapse:collapse;margin-bottom:18px;font-size:14.5px}}
.spec-tbl th,.spec-tbl td{{padding:10px 12px;border-top:1px solid var(--line);text-align:left}}
.spec-tbl th{{width:128px;color:var(--muted);font-weight:700;background:#F8FAFC}}
.spec-tbl tr:last-child th,.spec-tbl tr:last-child td{{border-bottom:1px solid var(--line)}}
.opt-box{{background:#F8FAFC;border:1px solid var(--line);border-radius:12px;padding:14px;margin-bottom:18px}}
.opt-hd{{font-size:13px;font-weight:800;color:#24384F;margin-bottom:10px}}
.ochips{{display:flex;flex-wrap:wrap;gap:6px;max-height:170px;overflow:auto}}
.ochip{{padding:6px 11px;border-radius:8px;border:1px solid #CBD5E1;background:#fff;font-size:13px;font-weight:700;color:var(--ink);cursor:pointer;font-family:inherit}}
.ochip.on{{background:var(--navy);color:#fff;border-color:var(--navy)}}
.btn.store{{background:#03C75A;color:#fff}}.btn.store:hover{{background:#02A94C}}
.buy-bar{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding-top:10px}}
.qty-wrap{{display:flex;align-items:center;gap:8px;background:#F8FAFC;border:1px solid #CBD5E1;border-radius:10px;padding:4px 10px;min-height:44px}}
.qty-wrap label{{font-size:13px;font-weight:700;color:var(--muted)}}
.qty-wrap input{{width:64px;border:0;background:transparent;font-size:15px;font-weight:800;text-align:center;color:var(--ink)}}
.b2b-note{{margin-top:20px;background:#0C2440;color:#DCE8F2;border-radius:12px;padding:16px 18px;font-size:13.5px;line-height:1.7}}
.b2b-note b{{color:var(--mint)}}
.rel-sec{{margin-top:42px}}.rel-sec h2{{font-size:20px;margin:0 0 14px}}
.rgrid{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}}
@media(max-width:900px){{.rgrid{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media(max-width:500px){{.rgrid{{grid-template-columns:1fr}}}}
.rcard{{display:flex;flex-direction:column;background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px;text-decoration:none;color:var(--ink);gap:10px}}
.rcard:hover{{border-color:var(--teal)}}
.rcard img{{width:100%;aspect-ratio:1/1;object-fit:contain}}
.rcard small{{display:block;font-size:11.5px;font-weight:800;color:var(--teal-d);margin-bottom:3px}}
.rcard b{{font-size:13.5px;line-height:1.4;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
</style>
</head>
<body>
{NAV_HTML}

<main class="w">
  <nav class="crumb" aria-label="현재 위치">
    <a href="/">홈</a> › <a href="/electrics/">전기·계장 자재 B2B</a> › <a href="/electrics/?brand={html.escape(brand)}">{html.escape(brand)}</a> › <span>{html.escape(code)}</span>
  </nav>

  <section class="pdetail">
    <div class="pphoto">
      <img src="{html.escape(img)}" alt="{html.escape(name)}" width="500" height="500" />
    </div>
    <div class="pinfo">
      <div class="ptags">
        <span class="tbrand">{html.escape(brand)}</span>
        <span class="tcat">{html.escape(cat)}</span>
      </div>
      <h1>{html.escape(name)}</h1>
      <p class="pcode-line">관리코드 <b>{html.escape(code)}</b> · 대표 모델 <b>{html.escape(model)}</b></p>

      <table class="spec-tbl">
        <tr><th>제조사</th><td>{html.escape(brand)} 정품</td></tr>
        <tr><th>공종 분류</th><td>{html.escape(cat)}</td></tr>
        <tr><th>거래 조건</th><td><b>별도 견적 문의</b> (법인 직거래 · 전자세금계산서 발행)</td></tr>
        <tr><th>기술 지원</th><td>규격 선정 검토 · 시험성적서·카탈로그 제공 · 현장 직배송 협의</td></tr>
      </table>

      {opt_section}

      <div class="buy-bar">
        <div class="qty-wrap"><label for="qtyInput">수량</label><input type="number" id="qtyInput" min="1" max="9999" value="1"></div>
        <button type="button" class="btn p" id="addCartBtn" style="flex:1;min-height:44px">견적함 담기</button>
        <a class="btn n" href="/electrics/#quote" id="directQuoteBtn" style="min-height:44px">바로 견적 요청</a>
{store_btn}      </div>

      <div class="b2b-note">
        <b>법인 직거래 안내</b> · 단가 및 납기는 발주 수량·현장 조건에 따라 공식 견적서로 안내드립니다. 직통 문의: <b>0507-1358-1482</b> / <b>contact@coreon-global.com</b>
      </div>
    </div>
  </section>

  <section class="rel-sec">
    <h2>같은 제조사 · 관련 자재</h2>
    <div class="rgrid">{rel_html}</div>
    <div style="margin-top:22px"><a class="btn g" href="/electrics/">← 전체 216종 카탈로그로 돌아가기</a></div>
  </section>
</main>

{FOOTER_HTML}
{DRAWER_HTML}
<script src="/assets/site-visit.js" defer></script>
{SHARED_CART_JS}
<script>
(function(){{
  var ITEM = {safe_item_json};
  var selectedOpt = ITEM.defaultOpt;
  var oc = document.getElementById('optChips');
  if(oc){{
    oc.addEventListener('click', function(e){{
      var b = e.target.closest('.ochip'); if(!b) return;
      oc.querySelectorAll('.ochip').forEach(function(el){{ el.classList.remove('on'); }});
      b.classList.add('on');
      selectedOpt = b.getAttribute('data-opt');
    }});
  }}
  function doAdd(){{
    var qty = Math.max(1, Number(document.getElementById('qtyInput').value)||1);
    if(window.CoreonCart){{
      window.CoreonCart.addToCart({{ code:ITEM.code, brand:ITEM.brand, name:ITEM.name, image:ITEM.image, option:selectedOpt, qty:qty }});
    }}
  }}
  document.getElementById('addCartBtn').addEventListener('click', doAdd);
  document.getElementById('directQuoteBtn').addEventListener('click', function(){{ doAdd(); }});
}})();
</script>
</body>
</html>"""
        with open(os.path.join(OUT_P_DIR, f"{code}.html"), "w", encoding="utf-8") as f:
            f.write(phtml)
    print(f"Generated {len(CATALOG)} static SEO product pages under {OUT_P_DIR}")


def update_sitemap():
    with open(SITEMAP_PATH, "r", encoding="utf-8") as f:
        xml = f.read()

    # Remove any prior /electrics/ entries for idempotency
    xml = re.sub(r"\s*<url>\s*<loc>https://www\.coreon-global\.com/electrics/[^<]*</loc>.*?</url>", "", xml, flags=re.S)

    entries = [
        f"  <url>\n    <loc>https://www.coreon-global.com/electrics/</loc>\n    <lastmod>{TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.9</priority>\n  </url>"
    ]
    for it in CATALOG:
        code = it["code"]
        entries.append(
            f"  <url>\n    <loc>https://www.coreon-global.com/electrics/p/{code}.html</loc>\n    <lastmod>{TODAY}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>"
        )

    addition = "\n" + "\n".join(entries) + "\n</urlset>"
    xml = xml.replace("</urlset>", addition)
    with open(SITEMAP_PATH, "w", encoding="utf-8") as f:
        f.write(xml)
    print(f"Updated sitemap.xml (+{len(entries)} URLs)")


if __name__ == "__main__":
    build_pillar_card_image()
    build_catalog_index()
    build_product_pages()
    update_sitemap()
