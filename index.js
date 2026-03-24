const fs = require("fs");
const path = require("path");
const { spawn } = require("child_process");
const qrcode = require("qrcode-terminal");
const { Client, LocalAuth } = require("whatsapp-web.js");

const PASTA_PROJETO = __dirname;
const PYTHON_BIN =
  process.env.PYTHON_BIN || path.join(PASTA_PROJETO, ".venv", "Scripts", "python.exe");
const BRIDGE_PY = path.join(PASTA_PROJETO, "bridge_whatsapp.py");

function resolverChromeExecutavel() {
  const candidatos = [
    process.env.CHROME_EXECUTAVEL,
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
    path.join(process.env.LOCALAPPDATA || "", "Google", "Chrome", "Application", "chrome.exe"),
  ].filter(Boolean);

  for (const caminho of candidatos) {
    if (fs.existsSync(caminho)) return caminho;
  }
  return null;
}

function executarCecilia(comando) {
  return new Promise((resolve, reject) => {
    const processo = spawn(PYTHON_BIN, [BRIDGE_PY, "--comando", comando], {
      cwd: PASTA_PROJETO,
      env: {
        ...process.env,
        PYTHONIOENCODING: "utf-8",
      },
      windowsHide: true,
    });

    let saida = "";
    let erros = "";

    processo.stdout.on("data", (chunk) => {
      saida += chunk.toString("utf8");
    });

    processo.stderr.on("data", (chunk) => {
      erros += chunk.toString("utf8");
    });

    processo.on("error", (erro) => {
      reject(erro);
    });

    processo.on("close", (codigo) => {
      const mensagem = saida.trim();
      if (codigo !== 0) {
        reject(new Error(erros || `Bridge Python finalizou com codigo ${codigo}.`));
        return;
      }
      if (!mensagem) {
        reject(new Error("Bridge Python nao retornou mensagem."));
        return;
      }
      resolve(mensagem);
    });
  });
}

const chromeExecutavel = resolverChromeExecutavel();
if (!chromeExecutavel) {
  console.warn(
    "[WhatsApp] Chrome nao encontrado automaticamente. " +
      "Defina CHROME_EXECUTAVEL ou rode: npx puppeteer browsers install chrome",
  );
}

const cliente = new Client({
  authStrategy: new LocalAuth({
    clientId: process.env.WHATSAPP_CLIENT_ID || "cecilia",
  }),
  puppeteer: {
    executablePath: chromeExecutavel || undefined,
    headless: process.env.HEADLESS_WPP === "true",
    args: [
      "--no-sandbox",
      "--disable-setuid-sandbox",
      "--disable-dev-shm-usage",
    ],
  },
});

cliente.on("qr", (qr) => {
  console.log("\n[WhatsApp] Escaneie o QR code abaixo com o celular:\n");
  qrcode.generate(qr, { small: true });
});

cliente.on("authenticated", () => {
  console.log("[WhatsApp] Sessao autenticada com sucesso.");
});

cliente.on("ready", () => {
  console.log("[WhatsApp] Bot conectado e pronto para receber comandos.");
});

cliente.on("auth_failure", (mensagem) => {
  console.error(`[WhatsApp] Falha de autenticacao: ${mensagem}`);
});

cliente.on("disconnected", (motivo) => {
  console.warn(`[WhatsApp] Desconectado: ${motivo}`);
});

cliente.on("message", async (mensagem) => {
  try {
    if (mensagem.fromMe) return;

    const texto = (mensagem.body || "").trim();
    if (!texto.startsWith("/")) return;

    console.log(`[Comando] ${mensagem.from}: ${texto}`);
    const resposta = await executarCecilia(texto);
    await mensagem.reply(resposta);
  } catch (erro) {
    console.error("[CecilIA] Erro ao processar mensagem:", erro.message || erro);
    await mensagem.reply(
      "⚠️ *CecilIA*\nNao consegui processar seu comando agora.\nTente novamente em alguns minutos.",
    );
  }
});

cliente.initialize();
