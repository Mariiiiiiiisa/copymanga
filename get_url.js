// 这个是获取每一页漫画的url
// 这里需要传入参数contentkey
// contentkey在响应页面中

var CryptoJs = require("F:\\vscode\\code\\js\\crypto-js");
var jojo = 'xxxmanga.woo.key';
var _0x15c7 = ['constructor', 'onmouseup', 'querySelector', 'enc', 'exports', 'querySelectorAll', 'Utf8', 'parse', 'splice', 'bind', 'prototype', 'Pkcs7', 'toString', 'createElement', 'append', 'call', '.comicContent-list\x20img', '__esModule', 'push', 'length', 'webpackJsonp', 'toStringTag', 'offsetTop', '\x22\x20class=\x22lazyload\x22/>', 'clientHeight', 'symbol', 'object', 'Module', '<img\x20data-src=\x22', 'getAttribute', 'create', 'defineProperty', 'scrollTo', 'substring', 'onscroll', 'stringify', 'scrollY', 'innerHTML', 'undefined', 'innerText', 'CBC', 'default', 'shift', 'Base64', '.imageData', 'body', 'offsetHeight', 'mode', '.comicContent-list', '\x22\x20src=\x22', 'url', '.comicCount', 'Hex', 'hasOwnProperty', 'AES', 'function'];

function get_url(contentkey) {
    (function (_0x57270c, _0x15c7ab) {
        var _0x1f937a = function (_0x5a37de) {
            while (--_0x5a37de) {
                _0x57270c['push'](_0x57270c['shift']())
            }
        };
        _0x1f937a(++_0x15c7ab)
    }(_0x15c7, 0x1d2));

    var _0x1f93 = function (_0x57270c, _0x15c7ab) {
        _0x57270c = _0x57270c - 0x0;
        var _0x1f937a = _0x15c7[_0x57270c];
        return _0x1f937a
    };

    _0x2774f9 = contentkey;
    _0x4f1bc2 = _0x2774f9[_0x1f93('0xf')](0x0, 0x10)
    _0x18aa36 = _0x2774f9[_0x1f93('0xf')](0x10, _0x2774f9['length'])
    _0xa3011c = CryptoJs['enc'][_0x1f93('0x2c')][_0x1f93('0x2d')](jojo)
    _0x1b5a66 = CryptoJs[_0x1f93('0x29')]['Utf8'][_0x1f93('0x2d')](_0x4f1bc2)

    _0x556014 = function (_0x361948) {
        var _0x5673da = CryptoJs[_0x1f93('0x29')][_0x1f93('0x22')][_0x1f93('0x2d')](_0x361948)
            , _0x46e939 = CryptoJs[_0x1f93('0x29')][_0x1f93('0x19')][_0x1f93('0x11')](_0x5673da);
        return CryptoJs[_0x1f93('0x24')]['decrypt'](_0x46e939, _0xa3011c, {
            'iv': _0x1b5a66,
            'mode': CryptoJs[_0x1f93('0x1d')][_0x1f93('0x16')],
            'padding': CryptoJs['pad'][_0x1f93('0x31')]
        })[_0x1f93('0x32')](CryptoJs['enc']['Utf8'])[_0x1f93('0x32')]()
    }(_0x18aa36)

    return _0x556014
};
