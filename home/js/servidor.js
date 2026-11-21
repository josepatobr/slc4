const WebSocket = require('ws');
const wss = new WebSocket.Server({ port: 4600 });

let clientesConectados = [];

wss.on('connection', (ws) => {
    console.log("cliente conectado!");
    clientesConectados.push(ws);

    ws.on('message', (message) => {
        const raw = message.toString();
        console.log(`Mensagem recebida: ${raw}`);
        
        let payload = raw;
        try {
            const parsed = JSON.parse(raw);
            payload = JSON.stringify(parsed);
        }
       catch (_) {
        }

        clientesConectados.forEach(client =>{
            if (client !== ws && client.readyState === WebSocket.OPEN){
                client.send(payload);
            }
       });
    });
    ws.on('close', () => {
        clientesConectados = clientesConectados.filter(client => client !== ws);
    });
});

process.stdin.on('data', (data) => {
    const textoMensagem = data.toString().trim();

    clientesConectados.forEach(client => {
        if (client.readyState === WebSocket.OPEN) {
            client.send(textoMensagem);
        }
    });
});

console.log("server esta pronto na porta 4600");