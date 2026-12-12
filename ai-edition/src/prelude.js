/* AI edition prelude: runs before the app. Inside Claude the page sits in a sandboxed frame where the
   File System Access pickers fail, so hide them and let the app use its upload / download fallbacks. */
(() => {
  for (const k of ['showSaveFilePicker', 'showOpenFilePicker', 'showDirectoryPicker']) {
    try { Object.defineProperty(window, k, {value:undefined, configurable:true, writable:true}); } catch (e) {}
  }
})();
