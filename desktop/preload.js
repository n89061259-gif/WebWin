const { contextBridge, shell } = require("electron");
contextBridge.exposeInMainWorld("webwin", {
  openExternal: (url) => {
    if (typeof url === "string" && url.startsWith("https://")) shell.openExternal(url);
  }
});
