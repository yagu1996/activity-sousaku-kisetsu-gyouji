# 第9回 創作的アクティビティと日本の季節行事 演習・確認テストアプリ

介護福祉士養成課程1年次（留学生対象・90分授業）向けの、Streamlit Webアプリです。

## 主な機能
- **全漢字上方ルビ表示**：`<ruby>` タグ（`ruby-position: over`）により、すべての漢字の真上にふりがなを表示します。
- **強制ライトモード**：`.streamlit/config.toml` とCSSにより、端末のダークモード設定に関わらず白背景・黒文字で見やすく表示します。選択状態ボタンは濃い青背景＋白文字です。
- **4つのタブ構成＆入力内容の保持**：
  1. **① こうぎ・ワークシート**：90分タイムスケジュールと季節行事メモ・創作工夫・安全配慮チェック・声かけ記入
  2. **② かくにんテスト（10もん）**：中程度の難易度による単一／複数選択10問
  3. **③ ふりかえり・ていしゅつ**：未入力項目の赤枠警告表示、自動採点、提出用テキストコピー、TXTダウンロード、Google Classroom起動ボタン
  4. **④ やさしいにほんご ようごしゅう**：キーワード検索機能付き
  ※ 別のページへ移動しても入力内容や選択肢はリセットされません。
- **データ保護**：学籍番号をキーにJSON形式で自動保存し、「ほぞんした データを ふくげんする」ボタンで復元できます。

## GitHub・Streamlit Community Cloud へのデプロイ手順

1. GitHubリポジトリに以下の構成でファイルをアップロードします。
   ```text
   your-repo/
   ├── .streamlit/
   │   └── config.toml        # 出力された config.toml を .streamlit/ フォルダに配置
   ├── session9_app.py
   ├── requirements.txt
   └── session9_README.md
   ```
2. [Streamlit Community Cloud](https://share.streamlit.io/) で **New app** をクリックし、リポジトリと Main file path に `session9_app.py` を指定して **Deploy!** を押します。
3. 発行されたURLを Google Classroom の課題（リンク）に貼り付けて学生へ配信します。
