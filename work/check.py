"""普段のデータを変更せず、作業中のコードを一時フォルダで検証。"""
from pathlib import Path
import tempfile
import sys
import shutil
import subprocess
import re


def run():
    from app import app, db, Post
    with app.app_context():
        db.create_all()
    c = app.test_client()
    def send(url, text=""):
        csrf = re.search('name="csrf_token" value="([^"]+)"', c.get('/').text).group(1)
        return c.post(url, data={'csrf_token':csrf, 'body':text}, follow_redirects=True)
    def check(ok, label):
        if not ok:
            raise AssertionError("NG " + label)
        print("OK", label)
    check(send('/posts',' ').status_code==400, '空白だけの投稿を拒否')
    check(send('/posts','あ'*141).status_code==400, '141文字を拒否')
    first='あ'*140
    check(first in send('/posts',first).text, '140文字を登録')
    html=send('/posts','２件目').text
    check(html.index('２件目')<html.index(first), '新しい順')
    html=send('/posts/1/edit','１件目を編集').text
    check('１件目を編集' in html and first not in html, '本文を編集')
    if hasattr(Post,'liked'):
        check('いいね済み' in send('/posts/1/like').text, 'いいねを付ける')
        check('いいね済み' not in send('/posts/1/like').text, 'いいねを外す')
    if hasattr(Post,'pinned'):
        html=send('/posts/1/pin').text
        check(html.index('１件目を編集')<html.index('２件目'), '上に固定')
        html=send('/posts/1/pin').text
        check(html.index('２件目')<html.index('１件目を編集'), '固定を解除')
    check(c.get('/posts/999/edit').status_code==404, '存在しない投稿')
    check(c.get('/posts/2/delete').status_code==405, 'リンクを開くだけでは消せない')
    check(c.post('/posts/2/delete').status_code==400, '確認用トークンのない削除を拒否')
    html=send('/posts/2/delete').text
    check('２件目' not in html and '１件目を編集' in html, '指定した投稿だけ削除')
    print('テスト完了。作業用DBの再起動・移行は別に確認してください。')


if __name__ == '__main__':
    src=Path(__file__).resolve().parent
    if sys.argv[1:]==['--temporary'] and not (src/'instance').exists():
        run()
    else:
        with tempfile.TemporaryDirectory() as temp:
            for name in ('app.py','check.py'):
                shutil.copy2(src/name,temp)
            for name in ('templates','static'):
                shutil.copytree(src/name,Path(temp)/name)
            subprocess.run([sys.executable,'check.py','--temporary'],cwd=temp,check=True)
