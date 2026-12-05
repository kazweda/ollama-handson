# Ollama + Python ハンズオン

PyEhime 勉強会用のハンズオン教材です。
ローカルLLM（Ollama）を Python から操作し、軽量なモデルを手元のPCだけで（オフラインでも）動かす体験をします。

```
ollama-handson/lesson1/
├── README.md           # 手順書（メイン）
├── STEP_UP.md          # 余力がある人向けのステップアップ課題
├── requirements.txt    # 必要なライブラリ (ollama など)
├── 01_check_ollama.py  # 疎通確認用（一番シンプルなコード）
├── 02_chat_stream.py   # チャット形式（ストリーミング）：TODOを埋めて完成させます
├── 03_vision.py        # 画像認識（vision）：TODOを埋めて完成させます
└── solution/           # 02・03 の完成版と Modelfile（詰まったときの参考に）
```

> 2026年8月のイベント当時は、これらのファイルがリポジトリ直下にありました。当時の状態は [`lesson1-2026` タグ](https://github.com/kazweda/ollama-handson/tree/lesson1-2026)で確認できます。

---

## なぜローカルLLM？

ChatGPT などのクラウドAIと違い、Ollama のローカルモデルは**モデルのダウンロードさえ済めば、インターネットに接続しなくても動きます**。

- **データが外に出ない**: プロンプトや回答は手元のPCの中だけで処理されます。社内文書・顧客情報・ソースコードなど、外部サービスに送れない情報も扱えます
- **ネットワークを遮断した環境で使える**: 社内の閉じたネットワーク、Webアクセスが制限された端末、電波の届かない現場や移動中でも動きます
- **利用料やアクセス制限を気にせず試せる**: API の従量課金や回数制限がなく、何度でも試行錯誤できます
- **同じモデルを使い続けられる**: ダウンロードしたモデルは手元に残るので、提供元の仕様変更や提供終了の影響を受けにくくなります

一方で、軽量モデルは大規模なクラウドAIに比べると精度や知識量で劣ります。「どんな用途なら軽量モデルで十分か」を体感するのも、このハンズオンの目的のひとつです。

実際にオフラインで動くことは、後半の「ハンズオン」で確かめます。

> **注意:** Ollama には `gemma4:cloud` のように `:cloud` が付いたクラウドモデルや Web 検索の機能もあり、これらを使うとプロンプトは Ollama のサーバーに送られます。Python から `--model gemma4:cloud` のように指定した場合も同じです。
> この教材の既定モデル（`gemma3:1b` / `gemma4:e2b`）はローカルモデルなので、特別な設定をしなくてもデータは外に出ません。
>
> 誤ってクラウドモデルを使わないようにしたい場合は、Ollama アプリの Settings で「Cloud」をオフにするのが手軽です。この設定は `~/.ollama/server.json` の `{"disable_ollama_cloud": true}` として保存され、ファイルを直接書き換えて Ollama を再起動しても同じです。Ollama 本体に対する設定なので、Python からの実行にも効きます。環境変数 `OLLAMA_NO_CLOUD=1` でも同じことができますが、Python 側ではなく Ollama アプリ側に設定する必要があります（設定方法は[公式FAQ](https://docs.ollama.com/faq)を参照）。

---

## 環境構築（事前準備）

Git・Python・VS Code のインストール手順（Windows/Mac別）は事前準備ガイド記事にまとめてあります。まだお済みでない方は先にご覧ください。

👉 [ハンズオン事前準備ガイド](https://netplan.co.jp/blog/2026/2026-08-14-handson-preparation-guide/)

準備ができたら、このリポジトリをクローンしてください（`~/repos` など、クラウド同期対象外のフォルダがおすすめです）。

```bash
mkdir -p ~/repos && cd ~/repos
git clone https://github.com/kazweda/ollama-handson.git
cd ollama-handson/lesson1
```

> **Windows の場合:** `~/repos` は `C:\Users\<ユーザー名>\repos` になります。デスクトップやドキュメントは OneDrive の同期対象になっていることが多いので避けてください。ユーザー名に日本語や空白が含まれる場合は、`C:\repos` のように日本語・空白を含まない場所を使うと確実です。
>
> Windows PowerShell 5.1（Windows 標準の PowerShell）では `&&` が使えないため、1 行目は次のように分けて実行してください（Git Bash や PowerShell 7 ではそのまま実行できます）。
>
> ```powershell
> mkdir ~/repos
> cd ~/repos
> ```

以降のコマンドは、この `lesson1` フォルダで実行します。

### 1. Ollama のインストール

https://ollama.com/download からダウンロードしてインストールしてください。

Ollama はデスクトップアプリとしても動作し、モデルのダウンロード・切り替えや、
チャットUIでの対話、画像・PDFのドラッグ&ドロップなど、GUIだけでも色々なことができます。
このハンズオンでは「モデルを起動しておき、裏側で動くAPIサーバーとしてPythonから呼び出す」
使い方がメインですが、興味がある方はアプリ単体でも触ってみてください。
詳しくは公式ドキュメント（https://docs.ollama.com/ ）を参照してください。

> 起動時に Claude Code や Codex などとの「アプリ連携」画面が表示されることがありますが、このハンズオンでは使いません。
> 「Connect」などは押さずに閉じてかまいません（Ollama 本体はバックグラウンドで動き続けます）。
> 連携すると外部ツールの設定が書き換わったり、クラウドモデルを使う設定になったりする場合があるので注意してください。
>
> また、Settings の「Expose Ollama to the network」はオフのままにしてください。オンにすると、同じネットワーク（会場のWi-Fiなど）にいる他の人からもあなたの Ollama を使えるようになります。

### 2. Python 環境

Python 3.11 以上を推奨します（3.10 は2026年10月でサポート終了のため）。お使いのPCにそれより新しいバージョンが入っていれば、そちらでも問題ありません。

インストールされていない場合は https://www.python.org/downloads/ からダウンロードしてください。Windows では、このページから入手できる Python install manager でのインストールがおすすめです。

> 環境によっては `python` を `python3` に、`pip` を `pip3` に読み替えてください。

```bash
# 仮想環境の作成
python -m venv .venv

# 仮想環境の有効化
# Windowsの場合:
.venv\Scripts\activate
# Mac/Linuxの場合:
source .venv/bin/activate

# ライブラリのインストール
pip install -r requirements.txt
```

### 3. モデルのダウンロード

モデルのダウンロードには時間がかかるため、先に済ませておきましょう（勉強会で参加する場合は、会場のネットワーク混雑を避けるため**事前に**お願いします）。

| モデル | サイズ | 特徴 |
|---|---|---|
| `gemma3:1b` | 約1GB | 軽量で高速。低スペックPCでも安心 |
| `gemma3:4b` | 約3GB | より自然な日本語。メモリに余裕があればおすすめ |

どちらか1つでOKです。迷ったら `gemma3:1b` から始めましょう。

```bash
# 軽量版（おすすめ）
ollama pull gemma3:1b

# 高品質版（メモリに余裕がある方）
ollama pull gemma3:4b
```

> **動作環境の目安:** GPUがない一般的なノートPCでもCPUだけで動作します。目安として `gemma3:1b` はRAM 4GB程度〜、`gemma3:4b` はRAM 8GB程度〜あれば快適に動きます。お使いのPCのメモリが少ない場合は `gemma3:1b` を選んでください。

> ステップアップの画像認識（`03_vision.py`）では、既定で `gemma4:e2b` を使います。ダウンロードは約4.6GB（Mac では約7.5GB）と大きいので、試したい方はこちらも事前にダウンロードしておいてください。RAM 32GB の Windows PC（GPU なし）と RAM 24GB の Mac で動作を確認しています。
>
> ```bash
> ollama pull gemma4:e2b
> ```

### 4. 動作確認

```bash
python 01_check_ollama.py
```

「接続成功です」のような返答が表示されれば準備完了です。

---

## ハンズオン

環境構築ができたら、次の順に進めます。

1. `python 01_check_ollama.py` を実行して、Ollama から返事が返ってくることを確認する（環境構築の「4. 動作確認」で済んでいればOK）
2. `02_chat_stream.py` の `# TODO` を埋めて、ストリーミング形式でチャットしてみる
3. Wi-Fi を切って（有線LANの場合はケーブルを抜いて）、もう一度チャットしてみる

これだけできれば、このハンズオンの目標は達成です。

> **詰まったときは:** `solution` フォルダに完成版があるので、参考にしてください（まずは見ずに挑戦してみましょう）。

> **オフラインでの確認:** 3 では、`01_check_ollama.py` や完成させた `02_chat_stream.py` を、ネットワークを切った状態で実行してください。インターネットにつながっていなくても返事が返ってくれば、モデルが手元のPCだけで動いていることを確かめられます。確認が終わったらネットワークを元に戻しましょう。
> モデルのダウンロード（`ollama pull`）はオフラインではできないので、試したいモデルは先にダウンロードしておいてください。

---

## Tips

### VS Code を使っている方へ

セットアップ方法や `import ollama` の波線（警告）対処は[事前準備ガイド](https://netplan.co.jp/blog/2026/2026-08-14-handson-preparation-guide/)を参照してください。

### よくあるエラー

| エラー | 原因 | 対処 |
|---|---|---|
| `could not connect to a running Ollama instance` | Ollama アプリが起動していない | Ollama アプリを起動する（メニューバー/タスクバーにアイコンが出ればOK） |
| `ConnectionError` | 同上 | 同上 |
| `model not found` / `NotFoundError` | モデル未ダウンロード | `ollama pull gemma3:1b` を実行 |
| `pip install` で「引数がない」エラー | ライブラリ名の指定忘れ | `pip install -r requirements.txt` または `pip install ollama` |
| `Import "ollama" could not be resolved` | VS Code が仮想環境を認識していない | 上記「VS Code を使っている方へ」を参照 |

---

## ステップアップ

余力がある人向けの課題は [STEP_UP.md](STEP_UP.md) にまとめました。

- **構造化出力（Structured Output）**: AIの回答をJSON形式で受け取り、Pythonの辞書として扱う。プログラムの一部として LLM を組み込むときに必須のテクニックです
- **画像認識（Vision）**: `03_vision.py` の `# TODO` を埋めて、画像を説明させる
- **Modelfile によるキャラ作成**、**語学学習パートナー**、**ローカルRAG** など

---

動いたコードや面白いプロンプトがあれば、ぜひプルリクエストや Issue で教えてください!

