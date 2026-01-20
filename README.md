## gunicorn-apm-demo（systemd + gunicorn + ddtrace-run 検証メモ）

### このEC2でやったこと（結論）
- **Phase A（計装なし）**: systemd の `gunicorn.socket` + `gunicorn.service` で起動し、`curl --unix-socket ...` で `"ok"` を確認
- **Phase B（計装あり）**: `ExecStart` を `ddtrace-run` でラップし、`DD_SERVICE/DD_ENV/DD_VERSION` が **systemd の Environment 経由**で ddtrace に入ることをログで確認

### 秘密情報の扱い
- **Datadog APIキーやSSH秘密鍵（`.pem` 等）は絶対にGitへコミットしない**（`.gitignore` 済み）

### お客さん向け案内（Phase A → Phase B 手順）
以下のように APM 計装ができましたので、参考にしていただけますと幸いです。  
基本的な考え方としては、`ExecStart=` の冒頭に **`ddtrace-run`** を挿入するイメージとなります。

#### 手順
1. **venv 上に ddtrace を導入するために、EC2 上で以下を実行する**

```bash
/makepla/env/bin/pip install -U ddtrace
/makepla/env/bin/ddtrace-run --version
```

2. **`ExecStart` を差し替える**
   - 前: `ExecStart=/makepla/env/bin/gunicorn ...`
   - 後: `ExecStart=/makepla/env/bin/ddtrace-run /makepla/env/bin/gunicorn ...`

3. **UST タグを systemd `Environment` で渡す（`ExecStart` の前に定義）**

```ini
Environment="DD_SERVICE=..."
Environment="DD_ENV=..."
Environment="DD_VERSION=..."
```

4. **systemd を再読み込みして `gunicorn` を再起動する**

```bash
sudo systemctl daemon-reload
sudo systemctl restart gunicorn.service
```

#### うまく見えない場合（任意チェック）
- Datadog Agent が同一ホストで動いていて、APM が有効（例: `curl -sS http://127.0.0.1:8126/info` が返る）かを確認してください。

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


