import argparse

import ollama  # noqa: F401 (TODO実装で使用します)

parser = argparse.ArgumentParser()
parser.add_argument('image', help='画像ファイルのパス')
parser.add_argument(
    '--model', default='gemma4:e2b',
    help='使用するモデル名 (default: gemma4:e2b)',
)
parser.add_argument(
    '--prompt',
    default='この画像を日本語で説明してください。',
    help='プロンプト',
)
args = parser.parse_args()

print(f"画像を解析中... (モデル: {args.model})")
try:
    # TODO: ollama.chat() を呼び出し、response に受け取ってください
    # ヒント: messages=[{'role': 'user', 'content': args.prompt,
    #        'images': [args.image]}]
    response = None

    print("-" * 20)
    print(response['message']['content'])
    print("-" * 20)
except Exception as e:  # noqa: BLE001 (ハンズオン用に全エラーを捕捉)
    print(f"エラーが発生しました: {e}")
    print("モデルがvisionに対応しているか確認してください: ollama show モデル名")
