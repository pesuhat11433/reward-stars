# 2026 回顧短片

21 秒、1080×1920、30fps。畫面全部由 `recap.html` 依時間算出，角色直接讀取 `index.html` 裡的頭像程式。

```sh
npm i @fontsource/chiron-goround-tc playwright   # 另外需要 ffmpeg、python3 + numpy
node render.mjs <node_modules/@fontsource 路徑> out          # 無聲影片分段
node render.mjs <node_modules/@fontsource 路徑> stills 4.5,7.4 # 只輸出指定秒數的靜態圖
python3 sound.py sound.wav
ffmpeg -f concat -i out/list.txt -i sound.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -shortest -movflags +faststart recap-2026.mp4
```

文字、造型、貼紙、照片內容都在 `recap.html` 各段 `scene(開始秒, 結束秒, …)` 裡修改。
