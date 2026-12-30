Pico　短文投稿アプリの実習キット
Python 3.12 を用意し、ZIPを展開してから始めます。PCで学習する一人用です。
架空のデータで試し、インターネットに公開しないでください。Xへの投稿や連携はありません。

■ 各フォルダの役割
work　　　　　　　ここで実習します。最初はデータベースを使う基本版です。
examples/00_memory　止めると投稿が消える実験用。登録と一覧のみです。
examples/01_basic　保存・編集・削除。配布時のworkの見本です。
examples/02_like　 いいねを付けたり外したりできます。
examples/03_pin　　さらに投稿を上に固定できます。
いいね追加コード.txt　A、B、Cの３カ所に追加するコードです。見出しや説明はコピーしないでください。

■ 初回の準備
requirements.txt があるPicoフォルダで、お使いのOSに合った手順を実行します。

Windows（コマンドプロンプト）
py -3.12 -m venv .venv
.venv\Scripts\activate.bat

Mac（ターミナル）
python3.12 -m venv .venv
source .venv/bin/activate

共通
python -m pip install -r requirements.txt

■ 消える投稿を試す
cd examples/00_memory
python -m flask --app app run

ブラウザで http://127.0.0.1:5000/ を開き、投稿します。Ctrl+C で停止し、
同じ起動コマンドを再実行して一覧を再読み込みします。確認後にもう一度 Ctrl+C で止めます。

■ 消えない投稿を試す
先ほどの examples/00_memory から移動する場合
cd ../../work

Picoフォルダから直接作業場所に移動する場合
cd work

以下の初期設定は最初の１回だけです。
python -m flask --app app db init
python -m flask --app app db migrate -m "create post"

migrations/versions 内のファイルの upgrade() で post の表を作ることを確認してから
python -m flask --app app db upgrade
python -m flask --app app run

■ 次の日に再開する
PicoフォルダからWindowsなら .venv\Scripts\activate.bat 、Macなら source .venv/bin/activate を実行します。
cd work
python -m flask --app app run

■ 機能を追加する
アプリを止め、work 全体を別名で退避してから変更します。変更前に戻したいときは、現時点のworkも別名で残し、
退避しておいたフォルダのコピーに work という名前を付けます。過去のコピーにはその後の投稿は含まれません。

本文どおり編集するか、次の段階の見本から app.py と templates/feed.html を同じ位置にコピーしてください。
作業用の instance、migrations、check.py は残します。見本のフォルダで起動すると別のDBになるのでご注意ください。

基本版からいいね版へ移るとき、work で実行
python -m flask --app app db migrate -m "add liked"
変更ファイルの upgrade() で liked の追加を確認したあと
python -m flask --app app db upgrade
python check.py
python -m flask --app app run

いいね版から固定版へ移るとき、対応するコードに変えてから work で実行
python -m flask --app app db migrate -m "add pinned"
変更ファイルの upgrade() で pinned の追加を確認したあと
python -m flask --app app db upgrade
python check.py
python -m flask --app app run

■ テスト
python check.py は一時フォルダで現在のコードを確認します。基本版９項目、いいね版11項目、固定版13項目。
通過した項目には OK と表示されます。変更前の投稿が残ったかはブラウザで別途ご確認ください。
work/instance/pico.sqlite に投稿を保存します。移行の前には work 全体を退避してください。
5000番が使用中の場合は run の後に --port 5050 を足し、ブラウザで http://127.0.0.1:5050/ を開いてください。
