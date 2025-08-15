let MAX_POINTS = 200;
let INTERVAL = 500;
let TIMEFRAME = 20;
const WIDTH = 900;
const HEIGHT = 200;
let graphs = {};
let intervalId = null;
let running = true;

const colors = ['#0f0', '#ff0', '#f80', '#f00', '#f0f', '#80f', '#0ff', '#08f']

function createGraph(statName) {
    const container = document.createElement('div');
    container.className = 'graph-container';

    const title = document.createElement('div');
    title.textContent = statName;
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
    document.getElementById(`value-${statName}`).textContent = parseInt(average);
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

    document.getElementById(`value-${statName}`).textContent = newValue;
}

function draw(ctx, data, color) {
    ctx.beginPath();
    ctx.strokeStyle = color;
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

async function fetchStats() {
    const res = await fetch('/stats');
    const stats = await res.json();

    for (const manager in stats) {
        for (const stat in stats[manager]) {
            const statName = manager + ' - ' + stat;
            if (!graphs[statName]) {
                createGraph(statName);
            }
            const value = stats[manager][stat];
            if (Array.isArray(value)) {
                // array of values : display multiple graphs in same chart
                updateMultipleGraphChart(statName, value)
            } else {
                // a single value to append to the graph
                updateSingleGraphChart(statName, value);
            }

        }
    }
}

function startFetching() {
    if (!intervalId) {
        MAX_POINTS = TIMEFRAME * 1000 / INTERVAL;
        console.log(`Fetching ${MAX_POINTS} elements, every ${ INTERVAL}ms displayed in a ${TIMEFRAME}s window`);
        intervalId = setInterval(fetchStats, INTERVAL);
    }
    fetchStats();
}

function stopFetching() {
    if (intervalId) {
        clearInterval(intervalId);  // clear graphs to avoid inconsistent spacing 
        clearGraphs();              // between points : they have no time data 
        intervalId = null;          // to place them correctly
    }
}

document.getElementById('timeframeSelect').addEventListener('change', (caller) => {
    const timeframe = caller.target.value;
    if (timeframe) {
        stopFetching();
        TIMEFRAME = timeframe
        startFetching();
    }
});

document.getElementById('toggleBtn').addEventListener('click', (caller) => {
    running = !running;
    if (running) {
        startFetching();
        caller.textContent = 'Pause';
    } else {
        stopFetching();
        caller.textContent = 'Resume';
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
