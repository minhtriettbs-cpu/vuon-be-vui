// Dựng index.html từ src/index.html: chuyển mọi <script> viết sẵn sang ES5
// để Safari trên iPad đời cũ (iOS 9 trở lên) vẫn chạy được.
// Cách dùng (một lần: npm install):  node build.js
const fs = require('fs'), path = require('path'), babel = require('@babel/core');
const SRC = path.join(__dirname, 'src', 'index.html'), OUT = path.join(__dirname, 'index.html');

// Các hàm có sẵn ở Safari mới nhưng thiếu ở iOS 9–10 (viết bằng ES5).
const POLY = `(function(){
var d=function(o,k,f){if(!o[k])Object.defineProperty(o,k,{value:f,writable:true,configurable:true})};
d(Object,'values',function(o){return Object.keys(o).map(function(k){return o[k]})});
d(Object,'entries',function(o){return Object.keys(o).map(function(k){return [k,o[k]]})});
d(Object,'assign',function(t){for(var i=1;i<arguments.length;i++){var s=arguments[i];if(s)for(var k in s)if(Object.prototype.hasOwnProperty.call(s,k))t[k]=s[k]}return t});
d(Array,'from',function(a,f){var r=[],n=a.length>>>0;if(typeof a=='string'||n)for(var i=0;i<n;i++)r.push(f?f(a[i],i):a[i]);else if(a&&a.forEach)a.forEach(function(x){r.push(f?f(x,r.length):x)});return r});
var A=Array.prototype;
d(A,'find',function(f,t){for(var i=0;i<this.length;i++)if(f.call(t,this[i],i,this))return this[i]});
d(A,'findIndex',function(f,t){for(var i=0;i<this.length;i++)if(f.call(t,this[i],i,this))return i;return -1});
d(A,'includes',function(x){return this.indexOf(x)>-1});
d(A,'fill',function(v){for(var i=0;i<this.length;i++)this[i]=v;return this});
var S=String.prototype;
d(S,'includes',function(x){return this.indexOf(x)>-1});
d(S,'startsWith',function(x){return this.indexOf(x)===0});
d(S,'repeat',function(n){return new Array(n+1).join(this)});
d(S,'padStart',function(n,c){var s=String(this);c=c||' ';while(s.length<n)s=c+s;return s.slice(-n)});
var E=window.Element&&Element.prototype;
if(E){d(E,'matches',E.webkitMatchesSelector||E.msMatchesSelector);
d(E,'closest',function(q){var e=this;while(e&&e.nodeType===1){if(e.matches(q))return e;e=e.parentNode}return null});
d(E,'remove',function(){if(this.parentNode)this.parentNode.removeChild(this)})}
if(window.NodeList)d(NodeList.prototype,'forEach',A.forEach);
})();
`;

// CSS: trước mỗi khai báo có clamp()/min()/max() chèn một bản dự phòng không dùng các hàm đó
// (Safari cũ bỏ qua khai báo nó không hiểu và dùng bản dự phòng).
function splitTop(s) { const out = []; let d = 0, cur = ''; for (const ch of s) { if (ch === '(') d++; if (ch === ')') d--; if (ch === ',' && d === 0) { out.push(cur.trim()); cur = ''; } else cur += ch; } out.push(cur.trim()); return out; }
function plain(v) {
  const re = /(^|[^\w-])(clamp|min|max)\(/;
  for (let m; (m = re.exec(v));) {
    const start = m.index + m[1].length, open = start + m[2].length; let d = 0, end = open;
    for (; end < v.length; end++) { if (v[end] === '(') d++; if (v[end] === ')' && --d === 0) break; }
    const args = splitTop(v.slice(open + 1, end));
    v = v.slice(0, start) + (m[2] === 'clamp' ? args[1] : args[0]) + v.slice(end + 1);
  }
  return v;
}
const cssFallback = css => css.replace(/([{;]\s*)([\w-]+)\s*:\s*([^;{}]*)/g, (all, pre, prop, val) => {
  if (!/(^|[^\w-])(clamp|min|max)\(/.test(val)) return all;
  return pre + prop + ':' + plain(val) + ';' + prop + ':' + val;
});

let html = fs.readFileSync(SRC, 'utf8'), n = 0;
html = html.replace(/<style>([\s\S]*?)<\/style>/g, (all, css) => '<style>' + cssFallback(css) + '</style>');
html = html.replace(/<script>([\s\S]*?)<\/script>/g, (all, code) => {
  const out = babel.transformSync(code, {
    babelrc: false, configFile: false, sourceType: 'script', compact: false, comments: false,
    presets: [['@babel/preset-env', { targets: { ios: '9' }, forceAllTransforms: true, modules: false }]],
  }).code;
  n++;
  // Chèn polyfill vào script lớn đầu tiên (script báo lỗi nhỏ ở trên cùng thì để nguyên).
  const poly = (n === 2) ? POLY : '';
  return '<script>\n' + poly + out + '\n</script>';
});
html = html.replace('<!-- NGUON -->', '');
fs.writeFileSync(OUT, html.replace(/^(<!DOCTYPE html>\s*)/i, '$1<!-- File này được dựng tự động từ src/index.html bằng "node build.js". Hãy sửa src/index.html. -->\n'));
console.log('Đã dựng index.html từ', n, 'đoạn script.');
