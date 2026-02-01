const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

let mainWindow;
let soryProcess;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    frame: false,
    transparent: true,
    backgroundColor: '#00000000',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true,
    },
  });

  mainWindow.loadFile('index.html');

  // Opção para habilitar devtools se necessário
  // mainWindow.webContents.openDevTools();
}

// Inicializar processo Go (Gateway)
function startSoryGateway() {
  const gatewayDir = path.join(__dirname, '..', 'gateway');

  // Agora usando 'go run .' para carregar todo o pacote sem compilação prévia
  soryProcess = spawn('go', ['run', '.'], {
    cwd: gatewayDir
  });

  soryProcess.stdout.on('data', (data) => {
    const output = data.toString();
    console.log(`Gateway: ${output}`);
    if (mainWindow) {
      mainWindow.webContents.send('sory-output', output);
    }
  });

  soryProcess.stderr.on('data', (data) => {
    console.error(`Gateway Error: ${data}`);
  });
}

app.whenReady().then(() => {
  createWindow();
  startSoryGateway();

  app.on('activate', function () {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', function () {
  if (process.platform !== 'darwin') {
    if (soryProcess) soryProcess.kill();
    app.quit();
  }
});

ipcMain.on('send-to-sory', (event, message) => {
  if (soryProcess) {
    soryProcess.stdin.write(message + '\n');
  }
});

ipcMain.on('app-quit', () => {
  app.quit();
});
