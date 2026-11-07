const WebSocket = require('ws');
const wss = new WebSocket.Server({ port: 4600 });

let clientesConectados = [];

wss.on('connection', (ws) => {
    console.log("cliente conectado!");
    clientesConectados.push(ws);

    ws.on('message', (message) => {
        console.log(`Mensagem recebida: ${message}`);
        
        clientesConectados.forEach(client => {
            if (client !== ws && client.readyState === WebSocket.OPEN) {
                client.send(message.toString());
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