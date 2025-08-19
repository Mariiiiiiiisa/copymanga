var CryptoJs = require("F:\\vscode\\code\\js\\crypto-js");
var dio = 'xxxmanga.woo.key'

function get_detail(result){
    var a = result['substring'](0, 16)
    var b = result['substring'](16, result['length'])
    var c = CryptoJs['enc']['Utf8']['parse'](dio)
    var d = CryptoJs['enc']['Utf8']['parse'](a)

    e = function (f) {
        var g = CryptoJs['enc']['Hex']['parse'](f)
            , h = CryptoJs['enc']['Base64']['stringify'](g);
        return CryptoJs['AES']['decrypt'](h, c, {
            'iv': d,
            'mode': CryptoJs['mode']['CBC'],
            'padding': CryptoJs['pad']['Pkcs7']
        })['toString'](CryptoJs['enc']['Utf8'])['toString']()
    }(b)

    var m = JSON['parse'](e)
    var w = m['groups']

    const r = new Array()
    for (const i of w['default']['chapters']) {
        const s = encodeURIComponent(i['name'])
        i['name'] = s
        r.push(i)
    }
    return r
}