# Video Captioning with ViT and GPT-2

Namago generates editable, time-coded English descriptions of video scenes. The right-to-left Persian interface includes a local video player, synchronized captions, and SRT and TXT export.

## Quick start

Use Python 3.11 and a recent browser with WebM support. From this directory, run

```shell
python -m pip install -r requirements.txt
python download_model.py
python app.py
```

The setup script verifies the model files and downloads missing weights (about 245 MB). On Windows, double-click **Start.cmd** after setup. Open [the local app](http://127.0.0.1:8544/) if needed. Press Ctrl+C in the server window to stop.

## Workflow

1. Choose a video or drag it onto the player. Use a browser-compatible MP4 or WebM between 0.1 seconds and five minutes long. Clips up to 30 seconds start processing automatically.
2. Use automatic segmentation or choose 2, 5 or 10 seconds per segment and click **Describe Video**. Stopping retains completed segments.
3. Click a timestamp to play from that point. Edit the caption in place to update the video track. Save your changes before switching videos.
4. Export SRT for subtitles or TXT for a timestamped transcript of visual descriptions. Empty entries are omitted.

## Method and limits

The browser decodes the video locally. Automatic mode compares small RGB frames at one-second intervals and splits on large changes or roughly every eight seconds. Each segment contributes three frames at 20%, 50% and 80% of its duration. A quantized ViT encoder processes them as a batch. The app averages the feature tensors with weights of 20%, 60% and 20% and passes the result to GPT-2 for greedy decoding.

This is a frame-based adaptation of a pretrained image captioner. It does not transcribe speech or model motion explicitly. Rapid actions can be missed, similar scenes can produce repeated captions, and the model can invent details. Review the output before publishing.

After setup the app works offline. Only the frame strips go to the local Python server on 127.0.0.1. It processes them in memory.

## Sources

- [Original ViT-GPT2 model by nlpconnect](https://huggingface.co/nlpconnect/vit-gpt2-image-captioning)
- [Quantized ONNX weights and vocabulary by Xenova](https://huggingface.co/Xenova/vit-gpt2-image-captioning/tree/077550ae0729f9af280c9d885ea9b0380fc8e815)
- [Flower sample video from MDN, CC0](https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.webm)
