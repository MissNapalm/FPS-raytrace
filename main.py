<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>JavaScript OOP FPS Raytracer</title>
    <style>
        body {
            margin: 0;
            padding: 0;
            background: #000;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            font-family: Arial, sans-serif;
        }
        
        canvas {
            border: 1px solid #333;
            background: #000;
        }
        
        .info {
            position: absolute;
            top: 10px;
            left: 10px;
            color: white;
            font-size: 12px;
        }
    </style>
</head>
<body>
    <canvas id="canvas" width="800" height="600"></canvas>
    <div class="info">
        WASD: Move | Arrow Keys: Turn
    </div>

    <script>
        class Vector2 {
            constructor(x, y) {
                this.x = x;
                this.y = y;
            }
            
            add(other) {
                return new Vector2(this.x + other.x, this.y + other.y);
            }
            
            multiply(scalar) {
                return new Vector2(this.x * scalar, this.y * scalar);
            }
        }

        class GameMap {
            constructor() {
                this.data = [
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
                this.width = 10;
                this.height = 10;
            }
            
            isWall(x, y) {
                const mapX = Math.floor(x);
                const mapY = Math.floor(y);
                
                if (mapX < 0 || mapX >= this.width || mapY < 0 || mapY >= this.height) {
                    return true;
                }
                
                return this.data[mapY][mapX] === 1;
            }
        }

        class Player {
            constructor(x, y) {
                this.position = new Vector2(x, y);
                this.angle = 0;
                this.moveSpeed = 0.03;  // Much slower movement
                this.rotSpeed = 0.02;   // Much slower rotation
            }
            
            update(input, gameMap) {
                // Rotation
                if (input.isPressed('ArrowLeft')) {
                    this.angle -= this.rotSpeed;
                }
                if (input.isPressed('ArrowRight')) {
                    this.angle += this.rotSpeed;
                }
                
                // Movement vectors
                const forward = new Vector2(Math.cos(this.angle), Math.sin(this.angle));
                const right = new Vector2(Math.cos(this.angle + Math.PI/2), Math.sin(this.angle + Math.PI/2));
                
                let newPosition = new Vector2(this.position.x, this.position.y);
                
                // Calculate movement
                if (input.isPressed('KeyW')) {
                    newPosition = newPosition.add(forward.multiply(this.moveSpeed));
                }
                if (input.isPressed('KeyS')) {
                    newPosition = newPosition.add(forward.multiply(-this.moveSpeed));
                }
                if (input.isPressed('KeyA')) {
                    newPosition = newPosition.add(right.multiply(-this.moveSpeed));
                }
                if (input.isPressed('KeyD')) {
                    newPosition = newPosition.add(right.multiply(this.moveSpeed));
                }
                
                // Collision detection
                if (!gameMap.isWall(newPosition.x, this.position.y)) {
                    this.position.x = newPosition.x;
                }
                if (!gameMap.isWall(this.position.x, newPosition.y)) {
                    this.position.y = newPosition.y;
                }
            }
        }

        class Ray {
            constructor(origin, angle) {
                this.origin = origin;
                this.direction = new Vector2(Math.cos(angle), Math.sin(angle));
            }
            
            cast(gameMap) {
                let position = new Vector2(this.origin.x, this.origin.y);
                const step = 0.01; // Much smaller step for precision
                let distance = 0;
                
                while (distance < 20) {
                    position = position.add(this.direction.multiply(step));
                    distance += step;
                    
                    if (gameMap.isWall(position.x, position.y)) {
                        return distance;
                    }
                }
                
                return 20;
            }
        }

        class Renderer {
            constructor(canvas) {
                this.canvas = canvas;
                this.ctx = canvas.getContext('2d');
                this.width = canvas.width;
                this.height = canvas.height;
                this.fov = Math.PI / 3;
                
                // Grey colors
                this.ceilingColor = '#666666';
                this.floorColor = '#333333';
            }
            
            render(player, gameMap) {
                this.clearScreen();
                this.renderWalls(player, gameMap);
            }
            
            clearScreen() {
                // Light grey ceiling
                this.ctx.fillStyle = this.ceilingColor;
                this.ctx.fillRect(0, 0, this.width, this.height / 2);
                
                // Dark grey floor
                this.ctx.fillStyle = this.floorColor;
                this.ctx.fillRect(0, this.height / 2, this.width, this.height / 2);
            }
            
            renderWalls(player, gameMap) {
                const numRays = this.width; // One ray per pixel for maximum resolution
                
                for (let i = 0; i < numRays; i++) {
                    const rayAngle = player.angle - this.fov/2 + (this.fov * i / numRays);
                    const ray = new Ray(player.position, rayAngle);
                    const distance = ray.cast(gameMap);
                    
                    // Fix fisheye effect
                    const correctedDistance = distance * Math.cos(rayAngle - player.angle);
                    
                    // Calculate wall height
                    const wallHeight = (this.height / correctedDistance) * 0.6;
                    const wallTop = (this.height - wallHeight) / 2;
                    
                    // Draw wall slice with distance-based shading
                    const brightness = Math.max(50, Math.floor(200 - distance * 8));
                    this.ctx.fillStyle = `rgb(${brightness}, ${brightness}, ${brightness})`;
                    
                    // Draw single pixel wide columns for perfect resolution
                    this.ctx.fillRect(i, wallTop, 1, wallHeight);
                }
            }
        }

        class InputHandler {
            constructor() {
                this.keys = {};
                this.setupEventListeners();
            }
            
            setupEventListeners() {
                document.addEventListener('keydown', (e) => {
                    this.keys[e.code] = true;
                });
                
                document.addEventListener('keyup', (e) => {
                    this.keys[e.code] = false;
                });
            }
            
            isPressed(keyCode) {
                return !!this.keys[keyCode];
            }
        }

        class Game {
            constructor() {
                this.canvas = document.getElementById('canvas');
                this.gameMap = new GameMap();
                this.player = new Player(1.5, 1.5);
                this.renderer = new Renderer(this.canvas);
                this.input = new InputHandler();
                
                this.start();
            }
            
            start() {
                this.gameLoop();
            }
            
            update() {
                this.player.update(this.input, this.gameMap);
            }
            
            render() {
                this.renderer.render(this.player, this.gameMap);
            }
            
            gameLoop() {
                this.update();
                this.render();
                requestAnimationFrame(() => this.gameLoop());
            }
        }

        // Initialize and start the game
        const game = new Game();
    </script>
</body>
</html>