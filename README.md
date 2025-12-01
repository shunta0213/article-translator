# Article Translator

PDFMathTranslateとOllamaを使用した**完全ローカル**のPDF翻訳サービスです。WebインターフェースとDockerコンテナで簡単に実行でき、複数の言語ペアに対応しています。

## 特徴

- **完全ローカルで動作** - APIキー不要、インターネット接続不要
- **Ollama対応** - オープンソースのLLMで翻訳（gemma2、qwen2.5、llama3など）
- Webインターフェースで簡単にPDFファイルをアップロード・翻訳
- PDFファイルの自動翻訳（数式も含む）
- Docker環境で簡単に実行
- 言語選択可能（デフォルト: 英語→日本語）
- バッチ処理対応（CLIモード）
- プライバシー保護 - データが外部に送信されない

## 必要要件

- Docker
- Docker Compose
- **Ollama**（ローカルで動作中）
- 最低8GB RAM（推奨16GB以上）

## 事前準備: Ollamaのセットアップ

このサービスはローカルで動作中のOllamaを使用します。

### 1. Ollamaのインストール

まだインストールしていない場合:

**macOS / Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows:**
[https://ollama.com/download](https://ollama.com/download) からインストーラーをダウンロード

### 2. Ollamaの起動

```bash
ollama serve
```

### 3. 推奨モデルのダウンロード

翻訳に使用するモデルをダウンロードします:

```bash
# 軽量・高速（推奨、初心者向け）
ollama pull gemma2:2b

# 高品質（より良い翻訳結果が必要な場合）
ollama pull gemma2:9b

# アジア言語に特化（中国語・日本語の翻訳に最適）
ollama pull qwen2.5:7b

# 汎用性の高いモデル
ollama pull llama3.1:8b
```

インストール済みモデルの確認:
```bash
ollama list
```

## セットアップ

### 1. リポジトリのクローン

```bash
git clone <repository-url>
cd article-translator
```

### 2. 環境変数の設定

```bash
cp .env.example .env
```

`.env`ファイルを編集してください:

```env
SOURCE_LANG=en
TARGET_LANG=ja
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=gemma2:2b  # ダウンロードしたモデル名
```

### 3. サービスの起動

```bash
docker-compose up --build
```

### 4. ブラウザでアクセス

[http://localhost:8000](http://localhost:8000) にアクセス

## 使い方

### Webインターフェース（推奨）

1. ブラウザで `http://localhost:8000` を開く

2. 翻訳元と翻訳先の言語を選択

3. PDFファイルをアップロード（ドラッグ&ドロップ または クリック）

4. 「翻訳を開始」ボタンをクリック

5. 翻訳が完了すると、自動的にダウンロードが始まります

### 対応言語コード

- `en` - 英語
- `ja` - 日本語
- `zh` - 中国語
- `ko` - 韓国語
- `es` - スペイン語
- `fr` - フランス語
- `de` - ドイツ語
- `it` - イタリア語
- `pt` - ポルトガル語
- `ru` - ロシア語

### CLIモード（上級者向け）

コマンドラインで直接翻訳を実行することもできます:

```bash
# 単一ファイルの翻訳
docker-compose run pdf-translator python -m src.main \
  -i /app/input/document.pdf \
  -o /app/output/document_ja.pdf \
  -s en \
  -t ja

# ディレクトリ内の全PDFファイルを翻訳
docker-compose run pdf-translator python -m src.main \
  -i /app/input \
  -o /app/output \
  -s en \
  -t ja
```

## ローカル開発

Dockerを使わずにローカルで開発する場合:

1. 依存パッケージのインストール

```bash
pip install -e .
```

2. Webサーバーの起動

```bash
python -m src.app
```

3. ブラウザで `http://localhost:8000` にアクセス

## プロジェクト構成

```
article-translator/
├── src/
│   ├── __init__.py
│   ├── app.py            # Flask Webアプリケーション
│   ├── main.py           # CLIアプリケーション
│   └── templates/
│       └── index.html    # Webインターフェース
├── input/                # 入力PDFファイル配置ディレクトリ（CLIモード用）
├── output/               # 翻訳済PDFファイル出力ディレクトリ（CLIモード用）
├── Dockerfile            # Dockerイメージ定義
├── docker-compose.yml    # Docker Compose設定
├── pyproject.toml        # Python依存関係
├── .env.example          # 環境変数テンプレート
├── .env                  # 環境変数（要作成）
└── README.md
```

## Ollamaモデルの選択と推奨設定

### 推奨モデル

使用するモデルは`.env`ファイルの`OLLAMA_MODEL`で設定できます:

| モデル | サイズ | メモリ使用量 | 特徴 | 推奨用途 |
|--------|--------|--------------|------|----------|
| **gemma2:2b** | 1.6GB | ~3GB | 軽量・高速 | 一般的な文書、テスト用（初心者向け） |
| gemma2:9b | 5.4GB | ~8GB | 高品質 | 専門的な文書、学術論文 |
| **qwen2.5:7b** | 4.7GB | ~6GB | アジア言語に特化 | 日本語・中国語の翻訳に最適 |
| llama3.1:8b | 4.7GB | ~6GB | 汎用性が高い | 一般的な翻訳 |

### Ollama推奨設定

Ollamaのパフォーマンスを最適化するための設定:

#### 1. 環境変数の設定（オプション）

`~/.ollama/` または環境変数で以下を設定:

```bash
# 並列リクエスト数（翻訳の場合は1を推奨）
export OLLAMA_NUM_PARALLEL=1

# コンテキストサイズ（大きなPDFの場合は増やす）
export OLLAMA_MAX_LOADED_MODELS=1

# GPU使用（NVIDIAの場合）
export OLLAMA_GPU_LAYERS=35
```

#### 2. モデルファイル（Modelfile）のカスタマイズ

より良い翻訳結果のためのカスタムモデル設定:

```bash
# custom-translator.modelfile を作成
cat > custom-translator.modelfile << 'EOF'
FROM gemma2:2b

PARAMETER temperature 0.3
PARAMETER top_p 0.9
PARAMETER repeat_penalty 1.1

SYSTEM """
You are a professional translator. Translate the given text accurately while preserving:
- Technical terminology
- Mathematical expressions
- Formatting and structure
- Context and meaning
"""
EOF

# カスタムモデルの作成
ollama create custom-translator -f custom-translator.modelfile
```

その後、`.env`で設定:
```env
OLLAMA_MODEL=custom-translator
```

#### 3. モデルのプリロード

翻訳開始前にモデルをメモリにロードしておくと高速化:

```bash
# モデルをプリロード（初回実行時のみ）
ollama run gemma2:2b "hello"
```

## 環境変数

`.env`ファイルで以下の設定が可能です:

```env
# デフォルトの翻訳元言語（Webインターフェースの初期値）
SOURCE_LANG=en

# デフォルトの翻訳先言語（Webインターフェースの初期値）
TARGET_LANG=ja

# Ollama設定
OLLAMA_HOST=http://ollama:11434
OLLAMA_MODEL=gemma2:2b

# Flaskのシークレットキー（本番環境では必ず変更してください）
SECRET_KEY=your-secret-key-here

# デバッグモード（開発時のみTrue）
DEBUG=False
```

## トラブルシューティング

### Ollamaに接続できない

Ollamaが起動しているか確認:
```bash
curl http://localhost:11434
# または
ollama list
```

起動していない場合:
```bash
ollama serve
```

### モデルのダウンロードが進まない

手動でモデルをダウンロード:
```bash
ollama pull gemma2:2b
```

ダウンロード済みのモデルを確認:
```bash
ollama list
```

### 翻訳が遅い

- より小さいモデル（gemma2:2b）を使用
- メモリを増やす（Docker Desktopの設定）
- CPUコア数を増やす

### ポート8000が使用中

別のポートを使用する場合は、`docker-compose.yml`の`ports`セクションを編集:

```yaml
ports:
  - "8080:8000"  # ホストの8080ポートにマッピング
```

### Docker ビルドエラー

キャッシュをクリアして再ビルド:

```bash
docker-compose down
docker-compose build --no-cache
docker-compose up
```

### アップロードサイズ制限

デフォルトは50MBです。変更する場合は[src/app.py](src/app.py:17)の`MAX_CONTENT_LENGTH`を編集してください。

### 翻訳エラーが発生する

Ollamaのログを確認:
```bash
# Ollamaのログを表示
journalctl -u ollama -f
# または
tail -f ~/.ollama/logs/server.log
```

モデルが正しくロードされているか確認:
```bash
ollama ps
```

## パフォーマンス最適化

### 推奨システム要件

- **最小**: 8GB RAM, 4 CPUコア
- **推奨**: 16GB RAM, 8 CPUコア
- **ストレージ**: モデルサイズ + 10GB以上

### モデルサイズとメモリ使用量

| モデル | ディスク | 実行時メモリ |
|--------|----------|--------------|
| gemma2:2b | 1.6GB | ~3GB |
| gemma2:9b | 5.4GB | ~8GB |
| qwen2.5:7b | 4.7GB | ~6GB |
| llama3.1:8b | 4.7GB | ~6GB |

### GPU対応（オプション）

GPUを使用する場合は、`docker-compose.yml`のollamaサービスに以下を追加:

```yaml
ollama:
  deploy:
    resources:
      reservations:
        devices:
          - driver: nvidia
            count: 1
            capabilities: [gpu]
```

## セキュリティに関する注意

- 本番環境では必ず`.env`の`SECRET_KEY`を変更してください
- `DEBUG=False`に設定してください
- HTTPSを使用することを推奨します（リバースプロキシ経由など）
- 完全ローカルで動作するため、翻訳データが外部に送信されることはありません

## 技術詳細

### pdf2zh CLI の使用

このプロジェクトは、pdf2zh の Python API ではなく、**CLI コマンド**を使用しています。これは pdf2zh 2.0 での API の一時的な非推奨化に対応するためです。

内部的に実行されるコマンド例:
```bash
pdf2zh input.pdf -li en -lo ja -s ollama:gemma2:2b -o output.pdf
```

環境変数:
- `OLLAMA_HOST`: Ollama サーバーのURL（例: `http://localhost:11434`）

### アーキテクチャ

```
User Request → Flask/CLI → PDFTranslator → pdf2zh CLI → Ollama → Translated PDF
```

1. **Flask Web App / CLI**: ユーザーインターフェース
2. **PDFTranslator**: 翻訳ロジックとエラーハンドリング
3. **pdf2zh CLI**: PDF翻訳エンジン（subprocess経由で実行）
4. **Ollama**: ローカルLLMバックエンド

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。

## 謝辞

このプロジェクトは[PDFMathTranslate (pdf2zh)](https://github.com/Byaidu/PDFMathTranslate)を使用しています。
