# TextEditor コマンドラインガイド

## 起動方法

### 方法1: 直接コマンドラインで実行（推奨）

```bash
# ファイルなしで起動
c:\git\editer\dist\TextEditor.exe

# ファイルを指定して起動
c:\git\editer\dist\TextEditor.exe C:\path\to\file.txt
```

### 方法2: バッチファイルを使用

```bash
# c:\git\editer\TextEditor.bat を任意のPATH上にコピーして使用

TextEditor.bat document.txt
TextEditor.bat
```

### 方法3: PowerShellスクリプトを使用

```powershell
# PowerShellで実行
powershell -File c:\git\editer\texteditor.ps1 document.txt

# または PowerShell プロファイルに以下を追加：
# function texteditor { & "c:\git\editer\dist\TextEditor.exe" @args }
```

### 方法4: PATHに追加（最も便利）

#### オプション A: セットアップスクリプトを実行
```bash
c:\git\editer\setup_path.bat
```
その後、コマンドプロンプトを再起動して、下記で起動可能：
```bash
TextEditor.exe document.txt
```

#### オプション B: 手動でPATHに追加
1. Windows キー + X を押して「システム」を開く
2. 「詳細情報」→「環境変数」
3. ユーザー環境変数の「Path」を編集
4. `c:\git\editer\dist` を追加
5. OK をクリック
6. コマンドプロンプトを再起動

その後は以下でどこからでも起動可能：
```bash
TextEditor.exe document.txt
TextEditor.exe
```

## 使用例

```bash
# テストファイルを開く
TextEditor.exe c:\git\editer\test_file.txt

# 複数ファイルを開く
TextEditor.exe file1.txt file2.txt

# 相対パスでも起動可能
cd Documents
TextEditor.exe memo.txt
```

## 機能

- ✅ ファイルの自動文字コード検出
- ✅ 複数文字コード対応（UTF-8, SJIS, EUC-JP, UTF-16, ASCII など）
- ✅ 正規表現による検索・置換（Ctrl+H）
- ✅ 見えない文字の可視化（Ctrl+Shift+W）
- ✅ ファイル保存時に文字コード指定可能
