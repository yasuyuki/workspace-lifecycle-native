export const title = "wl finish result notice";
export const state = (v) => {
  if (v.read) return "知らせは出ず、ID で結果を読んだ";
  if (v.notice === "unread") return "知らせが未読";
  if (v.notice === "held") return "別の finish の wl wait が知らせを預かり中";
  if (v.notice === "shown") return "知らせを表示済み";
  if (v.notice === "lost") return "預かった知らせが消えた";
  if (v.ended) return v.worker === "dead" ? "終わったが知らせは作られない" : "終わりを記録済み、知らせは未作成";
  return v.worker === "dead" ? "worker が停止、次の command 待ち" : "background work 中";
};
export const step = (a) => ({
  WorkerDies: "worker が落ちる",
  CommandRestartsWorker: "次の command が worker を起動し直す",
  WorkerSavesEnd: "統合、退役、needs-action のどれかで終わる",
  WorkerCreatesNotice: "worker が知らせを作る",
  CommandShowsNotice: "次の command が知らせを表示する",
  OtherWaitTakesNotice: "別の finish の wl wait が知らせを取る",
  OtherWaitEnds: "その wl wait が終わり、知らせを表示する",
  OtherWaitStopped: "その wl wait が途中で止められる",
  CallerReadsById: "wl wait か wl status に finish の ID を渡す",
  Done: null,
}[a] ?? a);
export const group = (v) =>
  v.read || v.notice === "shown" ? "done"
  : v.notice === "lost" || v.worker === "dead" ? "attention"
  : v.ended ? "notice" : "work";
export const colors = { work: "blue", notice: "purple", attention: "orange", done: "teal" };
