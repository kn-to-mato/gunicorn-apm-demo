## gunicorn-apm-demo（systemd + gunicorn + ddtrace-run 検証メモ）

### このEC2でやったこと（結論）
- **Phase A（計装なし）**: systemd の `gunicorn.socket` + `gunicorn.service` で起動し、`curl --unix-socket ...` で `"ok"` を確認
- **Phase B（計装あり）**: `ExecStart` を `ddtrace-run` でラップし、`DD_SERVICE/DD_ENV/DD_VERSION` が **systemd の Environment 経由**で ddtrace に入ることをログで確認

### 秘密情報の扱い
- **Datadog APIキーやSSH秘密鍵（`.pem` 等）は絶対にGitへコミットしない**（`.gitignore` 済み）

### 重要な注意（socket activation と `--bind` の罠）
systemd socket activation を使う場合、gunicorn は内部で `LISTEN_FDS` を読み取り **fd 3..** を自動で使います。

このとき **`--bind fd://3` を明示すると、fd 3 が重複して扱われて fd が close され、`Bad file descriptor` で落ちます**。

よって socket activation の構成では、`--bind ...` は **付けない**（または `LISTEN_FDS/LISTEN_PID` を無効化する等の対策が必要）です。

### 作成したパス（お客さん寄せ）
- venv: `/makepla/env`
- app: `/makepla/www/makepla_storedev/makepla_storedev/wsgi.py`（`makepla_storedev.wsgi:application`）
- log: `/makepla/log/gunicorn.log`
- socket: `/makepla/www/makepla_storedev/gunicorn.sock`

### systemd unit テンプレ
- `systemd/gunicorn.socket`
- `systemd/gunicorn.service.phase-a`
- `systemd/gunicorn.service.phase-b`

### 疎通確認
```bash
curl --unix-socket /makepla/www/makepla_storedev/gunicorn.sock http://localhost/
```


