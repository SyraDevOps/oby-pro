const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('soryAPI', {
    send: (message) => ipcRenderer.send('send-to-sory', message),
    onResponse: (callback) => ipcRenderer.on('sory-output', (event, data) => callback(data)),
    quit: () => ipcRenderer.send('app-quit')
});
