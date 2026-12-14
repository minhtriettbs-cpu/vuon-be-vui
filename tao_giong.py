"""Thu sẵn giọng đọc nữ tiếng Việt cho app Vườn bé vui (chạy 1 lần; thêm câu mới thì chạy lại – chỉ tạo câu còn thiếu).

Chạy (trong thư mục 'phan mem'):
    .venv\\Scripts\\python.exe vuon-be-vui\\tao_giong.py
    .venv\\Scripts\\python.exe vuon-be-vui\\tao_giong.py --giong "Mỹ Duyên" --toc-do 0.95

Giọng: VieNeu-TTS chạy offline (giống app be_hoc). Mặc định "Thùy Dung" – giọng nữ đọc tin tức.
Danh sách câu lấy từ hàm allPhrases() trong index.html (chạy bằng Node), nên không bao giờ lệch với app.
Kết quả: audio/*.mp3 + audio/am_thanh.js (bảng câu -> file) mà index.html nạp.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

GOC = Path(__file__).resolve().parent
AUDIO = GOC / "audio"
sys.path.insert(0, str(GOC.parent / "be_hoc"))
from tao_giong import lam_dep, SR_RA  # noqa: E402  (dùng chung cách làm đẹp âm thanh của be_hoc)

NODE = r"""
const fs=require('fs'),vm=require('vm');
const html=fs.readFileSync(process.argv[1],'utf8');
const js=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].pop()[1];
const P=new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>'':k===Symbol.iterator?function*(){}:k==='length'?0:P,
  apply:()=>P,construct:()=>P,set:()=>true});
const ctx={document:P,localStorage:P,Audio:P,speechSynthesis:P,navigator:{},window:{},console,performance,
  setTimeout:()=>0,setInterval:()=>0,clearTimeout(){},clearInterval(){},getSelection:P};
vm.createContext(ctx);vm.runInContext(js,ctx);
process.stdout.write(JSON.stringify(ctx.window.allPhrases()));
"""


def lay_cau():
    r = subprocess.run(["node", "-e", NODE, str(GOC / "src" / "index.html")], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit("Không đọc được danh sách câu từ index.html:\n" + r.stderr)
    return [" ".join(c.split()) for c in json.loads(r.stdout)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--giong", default="Thùy Dung")
    ap.add_argument("--toc-do", type=float, default=0.9, help="1.0 = tốc độ gốc; 0.9 = chậm hơn một chút cho bé")
    ap.add_argument("--chi-xem", action="store_true", help="chỉ liệt kê câu, không tạo")
    a = ap.parse_args()

    cau = lay_cau()
    AUDIO.mkdir(exist_ok=True)
    bang, can_tao = {}, []
    for c in cau:
        ten = hashlib.sha1(f"{a.giong}|{a.toc_do}|{c}".encode("utf-8")).hexdigest()[:12] + ".mp3"
        bang[c] = "audio/" + ten
        if not (AUDIO / ten).exists():
            can_tao.append((c, AUDIO / ten))
    print(f"Tổng {len(cau)} câu, cần tạo {len(can_tao)} câu (giọng {a.giong}, tốc độ {a.toc_do}).", flush=True)
    if a.chi_xem:
        print("\n".join(cau))
        return
    if can_tao:
        os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
        import soundfile as sf
        from vieneu import Vieneu
        t0 = time.time()
        vn = Vieneu()
        sr = getattr(vn, "sample_rate", 48000)
        print(f"Đã nạp VieNeu sau {time.time() - t0:.0f}s", flush=True)
        t0, loi = time.time(), []
        for i, (c, path) in enumerate(can_tao, 1):
            try:
                x = np.concatenate([np.asarray(k, "float32") for k in vn.infer_stream(c, voice=a.giong)])
                tmp = path.with_suffix(".tmp.mp3")
                sf.write(tmp, lam_dep(x, sr, a.toc_do), SR_RA, format="MP3", subtype="MPEG_LAYER_III")
                tmp.replace(path)
            except Exception as e:
                loi.append(c)
                print(f"  LỖI '{c}': {e}", flush=True)
            if i % 10 == 0 or i == len(can_tao):
                con = (time.time() - t0) / i * (len(can_tao) - i)
                print(f"  {i}/{len(can_tao)} câu – còn khoảng {con / 60:.0f} phút", flush=True)
        if loi:
            print(f"{len(loi)} câu lỗi – chạy lại lệnh để thử lại.")
    co = {c: f for c, f in bang.items() if (GOC / f).exists()}
    (AUDIO / "am_thanh.js").write_text("self.AM = " + json.dumps(co, ensure_ascii=False, indent=0) + ";\n", encoding="utf-8")
    # Xoá file mp3 cũ không còn dùng (câu đã đổi).
    dung = {Path(f).name for f in co.values()}
    for f in AUDIO.glob("*.mp3"):
        if f.name not in dung:
            f.unlink()
    print(f"Xong: {len(co)}/{len(bang)} câu có giọng đọc -> audio/am_thanh.js", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
