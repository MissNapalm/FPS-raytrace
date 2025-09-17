// Simple 2D Vector
function Vector(x, y) {
    return {x, y};
}

// Game map
const MAP = [
    [1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,1],
    [1,0,1,0,0,0,0,1,0,1],
    [1,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,1,1,0,0,0,1],
    [1,0,0,0,1,1,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,1],
    [1,0,1,0,0,0,0,1,0,1],
    [1,0,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1]
];

// Player
const player = {
    x: 1.5,
    y: 1.5,
    angle: 0
};

// Input
const keys = {};

// Canvas
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');

// Check if position is a wall
function isWall(x, y) {
    const mx = Math.floor(x);
    const my = Math.floor(y);
    
    if (mx < 0 || mx >= 10 || my < 0 || my >= 10) return true;
    return MAP[my][mx] === 1;
}

// Cast a single ray and return distance + wall hit info
function castRay(x, y, angle) {
    const dx = Math.cos(angle);
    const dy = Math.sin(angle);
    
    let rayX = x;
    let rayY = y;
    let distance = 0;
    
    while (distance < 20) {
        rayX += dx * 0.01;
        rayY += dy * 0.01;
        distance += 0.01;
        
        if (isWall(rayX, rayY)) {
            // Calculate which side of the wall we hit for texture mapping
            const hitX = rayX - dx * 0.01;
            const hitY = rayY - dy * 0.01;
            
            // Determine if we hit a vertical or horizontal wall
            const wallX = Math.floor(rayX);
            const wallY = Math.floor(rayY);
            const prevWallX = Math.floor(hitX);
            const prevWallY = Math.floor(hitY);
            
            let textureX;
            let isVertical = false;
            
            if (wallX !== prevWallX) {
                // Hit vertical wall
                isVertical = true;
                textureX = hitY - Math.floor(hitY);
            } else {
                // Hit horizontal wall
                textureX = hitX - Math.floor(hitX);
            }
            
            return { distance, textureX, isVertical };
        }
    }
    
    return { distance: 20, textureX: 0, isVertical: false };
}

// Update player movement
function update() {
    if (keys['ArrowLeft']) player.angle -= 0.02;
    if (keys['ArrowRight']) player.angle += 0.02;
    
    const speed = 0.03;
    let newX = player.x;
    let newY = player.y;
    
    if (keys['KeyW']) {
        newX += Math.cos(player.angle) * speed;
        newY += Math.sin(player.angle) * speed;
    }
    if (keys['KeyS']) {
        newX -= Math.cos(player.angle) * speed;
        newY -= Math.sin(player.angle) * speed;
    }
    if (keys['KeyA']) {
        newX += Math.cos(player.angle - Math.PI/2) * speed;
        newY += Math.sin(player.angle - Math.PI/2) * speed;
    }
    if (keys['KeyD']) {
        newX += Math.cos(player.angle + Math.PI/2) * speed;
        newY += Math.sin(player.angle + Math.PI/2) * speed;
    }
    
    // Collision
    if (!isWall(newX, player.y)) player.x = newX;
    if (!isWall(player.x, newY)) player.y = newY;
}

// Simple brick texture function
function getBrickTexture(textureX, textureY) {
    // Create a brick pattern
    const brickWidth = 0.3;
    const brickHeight = 0.2;
    
    // Offset every other row
    const row = Math.floor(textureY / brickHeight);
    const adjustedX = (row % 2 === 0) ? textureX : textureX + brickWidth / 2;
    
    // Check if we're on a brick edge (mortar)
    const xInBrick = (adjustedX % brickWidth) / brickWidth;
    const yInBrick = (textureY % brickHeight) / brickHeight;
    
    const mortarThickness = 0.1;
    
    if (xInBrick < mortarThickness || xInBrick > (1 - mortarThickness) ||
        yInBrick < mortarThickness || yInBrick > (1 - mortarThickness)) {
        return 0.4; // Darker mortar
    } else {
        return 0.8; // Lighter brick
    }
}

// Render the scene
function render() {
    // Clear screen
    ctx.fillStyle = '#666';
    ctx.fillRect(0, 0, 800, 300);
    ctx.fillStyle = '#333';
    ctx.fillRect(0, 300, 800, 300);
    
    // Cast rays
    const fov = Math.PI / 3;
    for (let x = 0; x < 800; x++) {
        const rayAngle = player.angle - fov/2 + (fov * x / 800);
        const rayResult = castRay(player.x, player.y, rayAngle);
        const distance = rayResult.distance;
        const textureX = rayResult.textureX;
        const isVertical = rayResult.isVertical;
        
        // Fix fisheye
        const correctedDistance = distance * Math.cos(rayAngle - player.angle);
        
        // Wall height
        const wallHeight = (600 / correctedDistance) * 0.6;
        const wallTop = (600 - wallHeight) / 2;
        const wallBottom = wallTop + wallHeight;
        
        // Base brightness from distance
        const baseBrightness = Math.max(50, 200 - distance * 8);
        
        // Make vertical walls slightly darker for depth
        const wallBrightness = isVertical ? baseBrightness * 0.8 : baseBrightness;
        
        // Draw textured wall column
        for (let y = wallTop; y < wallBottom; y++) {
            // Calculate texture Y coordinate
            const textureY = (y - wallTop) / wallHeight;
            
            // Get texture value
            const textureValue = getBrickTexture(textureX, textureY);
            
            // Apply texture to brightness
            const finalBrightness = Math.floor(wallBrightness * textureValue);
            
            ctx.fillStyle = `rgb(${finalBrightness}, ${finalBrightness}, ${finalBrightness})`;
            ctx.fillRect(x, y, 1, 1);
        }
    }
}

// Game loop
function gameLoop() {
    update();
    render();
    requestAnimationFrame(gameLoop);
}

// Input handling
document.addEventListener('keydown', e => keys[e.code] = true);
document.addEventListener('keyup', e => keys[e.code] = false);

// Start game
gameLoop();