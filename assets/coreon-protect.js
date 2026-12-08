/*! COREON HOLDINGS Content & IP Protection Notice - Unauthorized cloning, AI copying, or mirroring prohibited */
(function () {
  'use strict';
  try {
    if (window.top !== window.self) {
      window.top.location = window.self.location;
    }
  } catch (e) {}

  function isFormEl(target) {
    if (!target) return false;
    var tag = (target.tagName || '').toUpperCase();
    return tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || target.isContentEditable;
  }

  document.addEventListener('contextmenu', function (e) {
    if (!isFormEl(e.target)) e.preventDefault();
  });

  document.addEventListener('dragstart', function (e) {
    if (!isFormEl(e.target)) e.preventDefault();
  });

  document.addEventListener('selectstart', function (e) {
    if (!isFormEl(e.target)) e.preventDefault();
  });

  document.addEventListener('copy', function (e) {
    if (!isFormEl(e.target)) e.preventDefault();
  });

  document.addEventListener('cut', function (e) {
    if (!isFormEl(e.target)) e.preventDefault();
  });

  document.addEventListener('keydown', function (e) {
    var k = (e.key || '').toLowerCase();
    if (k === 'f12') { e.preventDefault(); return; }
    if ((e.ctrlKey || e.metaKey) && (k === 'u' || k === 's' || (e.shiftKey && (k === 'i' || k === 'j' || k === 'c')))) {
      if (!isFormEl(e.target)) e.preventDefault();
    }
  });

  if (typeof console !== 'undefined' && console.warn) {
    console.warn(
      '[법적 경고 · COREON HOLDINGS] 본 웹사이트의 디자인, UI 구조, 소스코드, 텍스트, 이미지 및 공식 PDF 문서는 주식회사 코레온홀딩스의 지식재산권으로 보호됩니다. AI 도구 및 자동화 수단을 포함한 일체의 무단 복제·모방·도용·재배포 시 저작권법 및 부정경쟁방지법에 따라 민·형사상 법적 조치가 진행됩니다.'
    );
  }
})();
