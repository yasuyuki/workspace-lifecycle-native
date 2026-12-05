# finish の終わりは呼び手が判定せず、`wl wait` が待つ

`wl finish` は受付だけで戻る（ADR 0006）。統合の後で作業を続ける呼び手は、終わりを待つ必要がある。これまでは呼び手が `wl status` を繰り返し読み、出力から終わりを自分で判定していた。この判定を2回誤った。funkot-player #162 では、退役後の出力の形が想定と違い、90 分待ち続けた。#183 では、`--finish ID` の出力が退役後も `"ok":true` のままで、`retired` を判定できずに約 55 分待ち続けた。その前には、`prepared` で値が入る `merged` を終わりと誤認した。終わりの定義は `Stage::is_terminal` にあったが、呼び手には見えていなかった。

そこで `wl wait [TASK] --finish ID` を置き、この定義で終わりまで待つ。統合または退役で終われば exit 0、needs-action なら exit 1 で、どちらも最後の finish を出力する。`wl finish` の出力には、その実行を待つ argv `wait_argv` を含める。呼び手はそれをそのまま実行し、段階を読まない。`status --finish` の出力にも同じ定義の `done` を加える。

次の案は採らなかった。

- `done` を出力に加えるだけにする案。終わりの判定は1か所に集まるが、待ちの loop と失敗時の扱いは呼び手ごとに書かれ続ける。
- `finish` 自体を終わりまで待たせる案。受付を command latency の基準の内に保つ（ADR 0008）ことと、統合を待たずに次の作業へ進めることを失う。

`wait` は呼び手が選んで待つ command で、command latency の基準の対象外である。常駐しない（ADR 0004）。待つ間も、毎回の読取りの前に他の command と同じ housekeeping を行う。止まった worker の起動し直しと、中断した退役の確定は、待つ間も続く。

`wait` が返した結果を後から変えないため、終わった実行の `runs/<id>.json` は変わらないことを形式検証の `TerminalRunIsFinal` で確かめる。
