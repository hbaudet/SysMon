let MAX_POINTS = 200;
let INTERVAL = 500;
let TIMEFRAME = 20;
const WIDTH = 900;
const HEIGHT = 200;
let graphs = {};
let intervalId = null;
let running = false;
let mode = "ws"
let socket;
let clientName = null;
let clientID = null;

const colors = ['#00FFFF', '#FF00FF', '#1E90FF', '#39FF14', '#FFFF33', '#FF6F00', '#9D00FF', '#FF1493']

function createGraph(statName) {
    const container = document.createElement('div');
    container.className = 'graph-container';

    const title = document.createElement('div');
    title.textContent = statName;
    title.className = "graph-title";
    container.appendChild(title);

    const canvas = document.createElement('canvas');
    canvas.width = WIDTH;
    canvas.height = HEIGHT;
    container.appendChild(canvas);

    const valueDisplay = document.createElement('div');
    valueDisplay.className = 'value';
    valueDisplay.id = `value-${statName}`;
    container.appendChild(valueDisplay);

    document.getElementById('graphs').appendChild(container);

    
    graphs[statName] = {
        canvas,
        ctx: canvas.getContext('2d'),
        data: []
    };
}

function updateMultipleGraphChart(statName, values) {
    const graph = graphs[statName];
    if (!graph) {
        return;
    }
    
    graph.ctx.clearRect(0, 0, WIDTH, HEIGHT);
    let index = 0;
    let average = 0;
    for (const value of values) {
        if (index == graph.data.length) {
            graph.data.push([]);
        }
        let array = graph.data[index];
        if (array.length >= MAX_POINTS) {
            array.shift();
        }
        array.push(value);
        draw(graph.ctx, array, colors[index % colors.length])
        average += value;
        index++;
    }

    average /= values.length;
    document.getElementById(`value-${statName}`).textContent = `Average : ${parseInt(average)}`;
}

function updateSingleGraphChart(statName, newValue) {
    const graph = graphs[statName];
    if (!graph) {
        return;
    }

    const data = graph.data;
    if (data.length >= MAX_POINTS) {
        data.shift();
    }
    data.push(newValue);

    graph.ctx.clearRect(0, 0, WIDTH, HEIGHT);
    draw(graph.ctx, graph.data, colors[0]);

    document.getElementById(`value-${statName}`).textContent = `Current ${newValue}`;
}

function draw(ctx, data, color) {
    ctx.beginPath();
    ctx.strokeStyle = color;
    ctx.lineWidth = 1;
    ctx.shadowColor = "white";
    ctx.shadowBlur = 5;
    for (let i = 0; i < data.length; i++) {
        const x = (i / (MAX_POINTS - 1)) * WIDTH;
        const y = HEIGHT - data[i] * HEIGHT / 100;
        if (i === 0) {
            ctx.moveTo(x, y);
        } 
        else {
            ctx.lineTo(x, y);
        }
    }
    ctx.stroke();
}

function clearGraphs() {
    const graphs_container = document.getElementById('graphs')
    while (graphs_container.firstChild) {
        graphs_container.removeChild(graphs_container.firstChild);
    }
    graphs = {};
}

function displayStats(managerStats, name) {
    for (const stat in managerStats) {
        const statName = name + ' - ' + stat;
        if (!graphs[statName]) {
            createGraph(statName);
        }
        const value = managerStats[stat];
        if (Array.isArray(value)) {
            // array of values : display multiple graphs in same chart
            updateMultipleGraphChart(statName, value)
        } else {
            // a single value to append to the graph
            updateSingleGraphChart(statName, value);
        }
    }
}

async function fetchStats() {
    const res = await fetch('/stats');
    if (!res.ok) {
        stopFetching();
        if (res.status == 403) {
            const errorData = await res.json();
            console.error("Forbidden:", errorData.error);
            alert("Access denied: " + errorData.error);
            document.getElementById("wsMode").click();
            return;
        }
        throw new Error(`Request failed with status ${res.status}`);
    }
    const stats = await res.json();

    for (const manager in stats) {
        displayStats(stats[manager], manager);
    }
}

function fetchFromWS() {
    try {
        socket = new WebSocket("ws://" + location.host + "/live_stats");
    }
    catch (err) {
        stopFetching();
        return;
    }

    socket.onerror = (err) => {
        stopFetching();
    };
    socket.onclose = (event) => {
        console.log("WebSocket closed");
        console.log("Close code:", event.code);
        console.log("Reason:", event.reason);
        console.log("Clean closure:", event.wasClean);
        stopFetching();
    };
    socket.onopen = () => {
        socket.onmessage = (event) => {
            try {
                const msg = JSON.parse(event.data);
                if (msg.status.localeCompare("connected") == 0) {
                    //welcome message
                    clientName = msg.client_name;
                    clientID = msg.id;
                    document.getElementById('systemTitle').textContent = `${msg.system.name} ${msg.system.os}-${msg.system.processor}`;
                    console.info(msg.content);
                } else {
                    //data message
                    displayStats(msg.data, msg.name);
                }

            } catch (err) {
                console.error(err);
                console.error("Invalid JSON from server:", event.data);
            }
        };
    };
}

function startFetching() {
    document.getElementById('toggleBtn').textContent = "Pause";
    running = true;
    if (mode.localeCompare("http") == 0) {
        if (!intervalId) {
            MAX_POINTS = TIMEFRAME * 1000 / INTERVAL;
            console.log(`Fetching ${MAX_POINTS} elements, every ${ INTERVAL}ms displayed in a ${TIMEFRAME}s window`);
            intervalId = setInterval(fetchStats, INTERVAL);
        }
        fetchStats();
    } else {
        fetchFromWS();
    }
}

function stopFetching() {
    document.getElementById('toggleBtn').textContent = "Start";
    running = false;
    clearGraphs();  
    if (intervalId) {
        clearInterval(intervalId);
        intervalId = null;
    }
    if (socket) {
        socket.close();
    }
}

document.getElementById("httpMode").addEventListener("change", () => {
    document.getElementById('getParams').style.display = '';
    const restart = running;
    stopFetching();
    mode = "http";
    if (restart) {
        startFetching();
    }
});

document.getElementById("wsMode").addEventListener("change", () => {
    document.getElementById('getParams').style.display = 'none';
    const restart = running;
    stopFetching();
    mode = "ws";
    if (restart) {
        startFetching();
    }
});

document.getElementById('timeframeSelect').addEventListener('change', (caller) => {
    const timeframe = caller.target.value;
    if (timeframe) {
        stopFetching();
        TIMEFRAME = timeframe
        startFetching();
    }
});

document.getElementById('toggleBtn').addEventListener('click', () => {
    if (!running) {
        startFetching();
    } else {
        stopFetching();
    }
});

document.getElementById('refreshSelector').addEventListener('input', (caller) => {
    stopFetching();
    refreshInterval = parseInt(caller.target.value);
    document.getElementById('refreshValue').textContent = refreshInterval;
    INTERVAL = refreshInterval;
    startFetching();
});

startFetching();
