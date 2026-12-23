/* SITE01(2026-11-17) + NAVER-ADS-CONV(2026-12-08) + NAVER-WCS-LIVE(2026-12-10: 공통키 적용, 실제 접수=lead)
   공식 홈페이지 방문 및 B2B 전환 집계 + 네이버 검색광고(네이버 애즈) 전환추적 연동.
   - 개인정보·쿠키 없이 페이지 경로, 유입 출처(UTM), 3대 전환(도입문의·PDF 다운로드·전화 클릭) 건수만 집계합니다.
   - 네이버 공통키(NAVER_WCS_ID, 예: 's_xxxxxxxxxxxx')를 입력하면 wcslog.js 공식 전환추적이 자동 활성화됩니다. */
(function () {
  try {
    if (window.__coreonSiteHit) return;
    window.__coreonSiteHit = 1;
    if (navigator.webdriver) return;

    // [설정] 네이버 검색광고 > 도구 > 전환추적에서 발급받은 공통키(s_로 시작)를 입력하십시오.
    var NAVER_WCS_ID = (typeof window.COREON_NAVER_WCS_ID === 'string' && window.COREON_NAVER_WCS_ID) || 's_29d63e7112';
    var HIT_ENDPOINT = 'https://estima.coreon-global.com/api/p2/site-hit';

    var q = new URLSearchParams(location.search), internal = false;
    try {
      if (q.get('coreon_internal') === '1') localStorage.setItem('coreon_internal', '1');
      if (q.get('coreon_internal') === '0') localStorage.removeItem('coreon_internal');
      internal = localStorage.getItem('coreon_internal') === '1';
    } catch (e) {}

    var rawUtm = (q.get('utm_source') || q.get('source') || '').toLowerCase();
    var src = /^[a-z0-9_\-]{1,24}$/.test(rawUtm) ? rawUtm : '';

    // 최초 유입 출처(특히 naver_ads_*)를 세션 동안 유지하여 페이지 이동 후 전환에도 귀속
    try {
      if (src) {
        sessionStorage.setItem('coreon_utm_src', src);
      } else {
        var savedSrc = sessionStorage.getItem('coreon_utm_src') || '';
        if (/^[a-z0-9_\-]{1,24}$/.test(savedSrc)) src = savedSrc;
      }
    } catch (e) {}

    if (!src) {
      var r = '';
      try { r = document.referrer ? new URL(document.referrer).hostname.toLowerCase() : ''; } catch (e) {}
      if (!r) src = 'direct';
      else if (/(^|\.)coreon-global\.com$/.test(r)) src = 'internal_nav';
      else if (/(^|\.)mail\.(naver|daum|google|nate)\.(com|net)$|(^|\.)outlook\.(live|office|office365)\.com$|(^|\.)mail\.yahoo\.com$|(^|\.)hiworks\.com$|(^|\.)worksmobile\.com$/.test(r)) src = 'mail_web';
      else if (/smartstore\.naver\.com$/.test(r)) src = 'smartstore';
      else if (/blog\.naver\.com$/.test(r)) src = 'naver_blog';
      else if (/(^|\.)naver\.com$/.test(r)) src = 'naver';
      else if (/(^|\.)google\./.test(r)) src = 'google';
      else if (/(youtube\.com|youtu\.be)$/.test(r)) src = 'youtube';
      else if (/(^|\.)kmong\.com$/.test(r)) src = 'kmong';
      else if (/(daum\.net|kakao\.com)$/.test(r)) src = 'daum_kakao';
      else if (/bing\.com$/.test(r)) src = 'bing';
      else src = 'other';
    }
    if (internal) src = 'qa_internal';

    function sendHit(path, source) {
      try {
        var img = new Image();
        try { img.referrerPolicy = 'no-referrer'; } catch (e) {}
        img.src = HIT_ENDPOINT + '?p=' + encodeURIComponent(path) + '&s=' + encodeURIComponent(String(source || src).slice(0, 24));
      } catch (e) {}
    }

    // 1. 일반 페이지 방문 기록
    sendHit(location.pathname, src);

    // 2. 네이버 애즈 공통 스크립트(wcslog.js) 자동 로드
    // 정적 공통 스크립트가 이미 로드된 페이지는 중복 로드·중복 유입 집계를 하지 않음(2026-12-24)
    if (NAVER_WCS_ID && /^s_[a-zA-Z0-9]+$/.test(NAVER_WCS_ID) && !internal && !window.wcs) {
      window.wcs_add = window.wcs_add || {};
      window.wcs_add['wa'] = NAVER_WCS_ID;
      window._nasa = window._nasa || {};
      var sc = document.createElement('script');
      sc.async = true;
      sc.src = '//wcs.naver.net/wcslog.js';
      sc.onload = function () {
        try {
          if (window.wcs) {
            window.wcs.inflow('coreon-global.com');
            window.wcs_do(window._nasa);
          }
        } catch (e) {}
      };
      (document.head || document.documentElement).appendChild(sc);
    }

    // 3. B2B 3대 전환 이벤트 자동 추적 (도입문의 · 공식 PDF 다운로드 · 전화 클릭)
    var lastConvTs = {};
    function fireConv(kind, naverType) {
      var now = Date.now();
      if (lastConvTs[kind] && (now - lastConvTs[kind]) < 3000) return;
      lastConvTs[kind] = now;
      sendHit('/conv/' + kind, src);
      if (!internal && NAVER_WCS_ID && window.wcs && typeof window.wcs.trans === 'function') {
        try {
          window.wcs.trans({ type: naverType, value: '1' });
        } catch (e) {}
      }
    }

    document.addEventListener('click', function (ev) {
      try {
        var el = ev.target && ev.target.closest ? ev.target.closest('a, button') : null;
        if (!el) return;
        // 협력사 연결(외부 이동) 클릭: /out/<협력사>/<위치> 로 건수만 집계 (PARTNER-OUT 2026-12-18)
        var out = (el.getAttribute('data-out') || '').toLowerCase();
        if (/^[a-z0-9_\-]{1,24}$/.test(out)) {
          var place = (el.getAttribute('data-out-place') || 'etc').toLowerCase();
          if (!/^[a-z0-9_\-]{1,24}$/.test(place)) place = 'etc';
          var k = 'out_' + out + '_' + place, now = Date.now();
          if (!(lastConvTs[k] && (now - lastConvTs[k]) < 3000)) { lastConvTs[k] = now; sendHit('/out/' + out + '/' + place, src); }
          return;
        }
        var href = (el.getAttribute('href') || '').trim();
        var lower = href.toLowerCase();
        if (!href) return;

        // 전환 1: 공식 PDF 다운로드 (카탈로그, 매뉴얼, 가격표, 브로슈어, 회사소개서)
        if (/\.pdf(\?.*|#.*)?$/i.test(lower)) {
          fireConv('pdf', 'custom001');
          return;
        }
        // 전환 2: 공식 전화 클릭 (0507-1358-1482)
        if (lower.indexOf('tel:') === 0) {
          fireConv('call', 'custom002');
          return;
        }
        // 전환 3: 도입문의 / 상담 메일 / 신청 버튼
        if (lower.indexOf('mailto:contact@coreon-global.com') === 0 ||
            lower.indexOf('/business-inquiry.html') !== -1 ||
            lower.indexOf('#apply') !== -1) {
          fireConv('inquiry', 'custom003');
          return;
        }
      } catch (e) {}
    }, true);

    // 전환 4: 문의 서버 접수 완료(접수번호 발급) = 네이버 '신청(lead)' 전환. 클릭이 아닌 실제 접수만 집계
    window.addEventListener('coreon:lead-received', function () {
      try {
        fireConv('lead', 'lead');
      } catch (e) {}
    });
  } catch (e) {}
})();
