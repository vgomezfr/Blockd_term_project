from cmu_graphics import *
from bossFunctions import *
from terrainFunctions import *
from PIL import Image
import os, pathlib
import random, copy

def loadSound(relativePath): # Given at OH from Ed post #462
    absolutePath = os.path.abspath(relativePath)
    url = pathlib.Path(absolutePath).as_uri()
    return Sound(url)

def initMedia(app):
    app.backgroundImage = CMUImage(Image.open('Images/start_background.png')) #https://www.pixil.art/art/mario-background-9f12f5c03f414cf
    app.brickImage = CMUImage(Image.open('Images/Mario_brick-min.jpg')) #https://spritestitch.fandom.com/wiki/Mario_Brick_Block
    app.playerImage = CMUImage(Image.open('Images/mario.png')) #https://blogs.loc.gov/now-see-hear/2023/08/from-the-national-recording-registry-super-mario-1985/
    app.coinImage = CMUImage(Image.open('Images/coin.png')) #https://www.pixilart.com/art/old-mario-coin-472d07fab986db3
    app.goombaImage = CMUImage(Image.open('Images/goomba.png')) #https://smbhacksw256.fandom.com/wiki/Goomba
    app.jumpImage = CMUImage(Image.open('Images/jumpingMario.png')) #https://www.pressthebuttons.com/2009/09/how-low-can-you-go-in-super-mario-bros.html
    app.bigImage = CMUImage(Image.open('Images/bigMario.png')) #https://www.pixilart.com/art/big-mario-super-mario-bros-d1e07ca5675dd75
    app.bigJumpImage = CMUImage(Image.open('Images/jumpingBigMario.png')) #https://www.pinterest.com/pin/an-artwork-from-the-super-mario-bros-the-lost-levels-challenges-from-the-official-artwork-set-for-nes-remix--781937554106021422/
    app.powerBlockImage = CMUImage(Image.open('Images/questionBlock.png')) #https://www.deviantart.com/kkiittuuss/art/Question-Block-275718719
    app.bowserHeadImage = CMUImage(Image.open('Images/bowserHead.png')) #https://smashboards.com/threads/the-official-smash-bros-4-character-logo-icon-database-and-requests-thread.326025/
    
    app.koopaImage0 = CMUImage(Image.open('Images/parakoopa-0.png')) #https://www.pixilart.com/art/green-koopa-paratroopa-922d28c517ef28f
    app.rightKoopaImage0 = CMUImage(Image.open('Images/rightParakoopa-0.png')) #reversed of above

    app.rightPlayerImage = CMUImage(Image.open('Images/mario.png')) #https://blogs.loc.gov/now-see-hear/2023/08/from-the-national-recording-registry-super-mario-1985/
    app.leftPlayerImage = CMUImage(Image.open('Images/leftMario.png')) #reversed of above
    app.leftBossImage = CMUImage(Image.open('Images/bowser.png')) #https://villains.fandom.com/wiki/Bowser_(Super_Mario)/Synopsis
    app.rightBossImage = CMUImage(Image.open('Images/rightBowser.png')) #reversed of above
    app.jumpImage = CMUImage(Image.open('Images/jumpingMario.png')) #https://www.pressthebuttons.com/2009/09/how-low-can-you-go-in-super-mario-bros.html
    app.leftJumpImage = CMUImage(Image.open('Images/leftJumpingMario.png')) #reversed of above
    app.fireballImage = CMUImage(Image.open('Images/fireball.gif')) #https://www.pixilart.com/art/mario-fireball-e8f2d3333f33d54
    app.jumpSound = loadSound('Sounds/jumpSound.mp3') #https://www.myinstants.com/en/instant/mario-jump/
    app.lossSound = loadSound('Sounds/lossMusic.mp3') #https://www.myinstants.com/en/instant/super-mario-death-23969/
    app.playerHitSound = loadSound('Sounds/hitmarker_2.mp3') #https://www.myinstants.com/en/instant/hitmarkermp3/
    app.bossHitSound = loadSound('Sounds/bongo-hit.mp3') #https://www.myinstants.com/en/instant/bongo-hit-57438/
    app.bgMusic = loadSound('Sounds/bgmusic.mp3') #https://www.myinstants.com/en/instant/mario/
    app.coinSound = loadSound('Sounds/coinSound.mp3') #https://www.myinstants.com/en/instant/coin-mario/
    app.peachesBgMusic = loadSound('Sounds/peaches-by-jack-black.mp3') #https://www.myinstants.com/en/instant/peaches-by-jack-black-90104/
    app.winMusic = loadSound('Sounds/winMusic.mp3') #https://www.myinstants.com/en/instant/mario-wins/
    app.powerUpSound = loadSound('Sounds/powerUpSound.mp3') #https://www.myinstants.com/en/instant/mario-power-up/
    app.powerDownSound = loadSound('Sounds/powerDown.mp3') #https://www.myinstants.com/en/instant/mario-power-up-down-16431/
    app.enemyHitSound = loadSound('Sounds/enemyHit.mp3') #https://www.myinstants.com/en/instant/nintendo-game-boy-startup-99643/

def onAppStart(app):
    app.highScore = 0
    app.displayHelp = False

    # Initializes all images and sounds used, with source urls in comments to the right
    # Images loaded using the PIL Image demos from Ed
    initMedia(app)

    app.height = 600 # Width and height should be in a 1.5 to 1 ratio for the grid to work properly
    app.width = int(1.5 * app.height) # But can be scaled at will otherwise
    app.stepsPerSecond = 32
    app.boardWidth, app.boardHeight = app.width, app.height
    app.rows = 10
    app.cols = 15
    app.cellWidth, app.cellHeight = app.boardWidth//app.cols, app.boardHeight//app.rows
    app.boardLeft, app.boardTop = 0, 0
    terrainReset(app)

    app.bWidth = 800 # Storing the width and the height for the boss screen
    app.bHeight = 600
    
    bossReset(app)

#################################### START SCREEN ##########################################################
def start_onScreenActivate(app):
    app.height = 600
    app.width = int(1.75 * app.height) # Base 900
    app.bgMusic.play(loop=True, restart=True)
    app.displayHelp = False

def start_redrawAll(app):
    drawImage(app.backgroundImage, 0, 0, width=app.width, height=app.height)

    drawRect(app.width/2, app.height/8, 0.4*app.width, app.height/8, fill='brown', align='center')
    drawLabel("B l o c k'd", app.width/2, app.height/8, size=56, fill='white', bold=True)

    drawRect(0.7*app.width, 0.25*app.height, app.width/3, (50/600)*app.height, fill='brown', align='center', rotateAngle=-16)
    drawLabel('Definitely not a Mario clone', 0.7*app.width, 0.25*app.height, size=20, rotateAngle=-16, fill='white')

    drawLabel(f'High score: {app.highScore}', app.width/8, app.height/8, size=30)
    drawLabel('Press h to show/hide help', app.width/4, app.height/2, size=24)

    if app.displayHelp:
        drawHelpWindow(app)
    else:
        drawLabel('Press s to start', app.width/2, 0.7*app.height, size=56)

def drawHelpWindow(app):
    windowLeft, windowTop, windowWidth, windowHeight = app.width/25, app.height/4, app.width/2, app.height/2
    cx = windowLeft + windowWidth/2
    drawRect(windowLeft, windowTop, windowWidth, windowHeight, fill='tan', border='brown', borderWidth=5)
    drawLabel('Press p at any time to pause', cx, windowTop + 0.1*windowHeight, fill='brown', size=20)
    drawLabel('Press and hold right arrow to move', cx, windowTop + 0.2*windowHeight, 
              fill='brown', size=20) # Centered on help board
    drawLabel('Press up arrow to jump', cx, windowTop + 0.3*windowHeight, fill='brown', size=20)
    drawLabel('Jump on enemies to hit them', cx, windowTop + 0.4*windowHeight, fill='brown', size=20)
    drawLine(windowLeft, windowTop + 0.5*windowHeight, windowLeft + windowWidth, windowTop + 0.5*windowHeight,
              fill='brown', lineWidth=5, dashes=True)
    
    drawLabel('(Boss level)', cx, windowTop + 0.6*windowHeight, fill='brown', size=20)
    drawLabel('Left and right arrows to move, up to jump', cx, windowTop + 0.7*windowHeight, fill='brown', size=20)
    
    drawLabel('Disclaimer:', cx, windowTop + 0.8*windowHeight, fill='brown', size=16)
    drawLabel('All images were imported with transparent backgrounds', cx, windowTop + 0.85*windowHeight, fill='brown')
    drawLabel('White backgrounds are not a game mechanic and are no cause for alarm', 
              cx, windowTop + 0.9*windowHeight, fill='brown')

def start_onKeyPress(app, key):
    if key == 's':
        app.bgMusic.pause()
        setActiveScreen('terrain')
    elif key == 'f':
        setActiveScreen('boss')
    elif key == 't':
        setActiveScreen('transition')
    elif key == 'h':
        app.displayHelp = not(app.displayHelp)

##################################### TERRAIN PART ###############################################
def terrain_onScreenActivate(app):
    app.height = 600 # Width and height should be in a 1.5 to 1 ratio for the grid to work properly
    app.width = int(1.5 * app.height) # But can be scaled at will otherwise; base is width=900, height=600
    app.stepsPerSecond = 32
    app.boardWidth, app.boardHeight = app.width, app.height
    app.rows, app.cols = 10, 15
    app.cellWidth, app.cellHeight = app.boardWidth//app.cols, app.boardHeight//app.rows
    app.boardLeft, app.boardTop = 0, 0
    app.patterns = ['floor', 'upstairs', 'downstairs', 'hole', 'volcano']
    app.bgMusic.play(loop=True)
    terrainReset(app)
    
def terrainReset(app):
    app.board = [[None for col in range(app.cols)] for row in range(app.rows)] # Clear the screen/board
    app.enemyList = [Enemy(7, 10)]
    app.coinPositions = {(5, 6)}
    app.paused = False
    app.player = Player(app.cellWidth, app.height - (3 * app.cellHeight))
    app.movingRight = False
    app.scrollCounter = 0
    app.gameOver = False
    app.gameWin = False
    app.currentPatternRow = 8
    app.currentPattern = Pattern('floor', 4, app.currentPatternRow)
    app.distance = 0
    app.score = 0
    app.enemyMoveCounter = 0
    app.powerBlocks = 0
    app.drawables = 3
    app.board[-1] = ['Block' for _ in range(app.cols)]
    app.board[-2] = ['Block' for _ in range(app.cols)]

def terrain_redrawAll(app):
    # Adaptation of 'drawBoard' from CS Academy, uses 'drawCell' and 'getCellLeftTop' from CS Academy
    drawScreen(app) 
    drawPlayer(app)
    drawEnemies(app)
    drawCoins(app)

    drawProgressBar(app)
    drawLabel(f'Score: {app.score}', app.width/4, app.height/10 + (20/600)*app.height, size=25)

    if app.paused:
        drawPauseMenu(app)
    
    if app.gameOver:
        if app.gameWin:
            drawLabel('You made it!', app.width/2, app.height/4, fill='green', size=50)
        else:
            drawLabel('Game Over!', app.width/2, app.height/4, fill='red', size=50)
            drawLabel('Press r to restart', app.width/2, 0.3 * app.height, size=20)
            drawLabel('Press Esc to return to menu', app.width/2, 0.35*app.height, size=20)

def drawEnemies(app):
    for enemy in app.enemyList:
        if enemy.type == 'koopa':
            image = app.rightKoopaImage0 if enemy.direction == 'right' else app.koopaImage0
            drawImage(image, enemy.col*app.cellWidth, enemy.row*app.cellHeight, 
                  width=app.cellWidth, height=app.cellHeight)
        else:
            drawImage(app.goombaImage, enemy.col*app.cellWidth, enemy.row*app.cellHeight, 
                width=app.cellWidth, height=app.cellHeight)

def terrain_onStep(app):
    if not app.paused and not app.gameOver:
        app.enemyMoveCounter += 1
        if app.enemyMoveCounter == 15:
            moveKoopas(app)
        if app.enemyMoveCounter == 30:
            moveEnemies(app)
            app.enemyMoveCounter = 0
        checkEnemyCollisions(app)
        checkCoinCollisions(app)
        if app.movingRight and not hittingBlock(app):
            app.scrollCounter += 1
            if app.scrollCounter == 5: # Allow for held-down scrolling motion
                scroll(app)
                app.scrollCounter = 0
        app.player.fall(app) # Ends the game if the player falls off the map
    if app.distance >= 1000:
        app.highScore = max(app.highScore, app.score)
        setActiveScreen('transition')

def moveEnemies(app):
    newPos = []
    for enemy in app.enemyList:
            moveEnemy(app, enemy, newPos)
    app.enemyList = newPos

def moveKoopas(app): # Move only the koopas, leave goombas in place
    newPos = []
    for enemy in app.enemyList:
        if enemy.type == 'koopa':
            moveEnemy(app, enemy, newPos)
        else:
            newPos.append(Enemy(enemy.row, enemy.col, direction=enemy.direction))
    app.enemyList = newPos

def moveEnemy(app, enemy, newPos):
    if enemy.direction == 'left':
        if enemy.col == 0: # Delete enemies that move off screen left
            return
        if canMoveLeft(app, enemy):
            newPos.append(Enemy(enemy.row, enemy.col - 1, type=enemy.type))
        else:
            newPos.append(Enemy(enemy.row, enemy.col, direction='right', type=enemy.type))
    elif enemy.direction == 'right':
        if canMoveRight(app, enemy):
            newPos.append(Enemy(enemy.row, enemy.col + 1, direction='right', type=enemy.type))
        else:
            newPos.append(Enemy(enemy.row, enemy.col, direction='left', type = enemy.type))

### Enemy position-determining helper functions ###
def canMoveLeft(app, enemy):
    unblocked = enemy.col > 0 and not enemyToLeft(app, enemy) and not isBlockedLeft(app, enemy)
    if enemy.type == 'koopa':
        return unblocked
    else:
        return isGroundToLeft(app, enemy) and unblocked

def canMoveRight(app, enemy):
    unblocked = enemy.col < app.cols - 1 and not enemyToRight(app, enemy) and not isBlockedRight(app, enemy)
    if enemy.type == 'koopa':
        return unblocked
    else:
        return isGroundToRight(app, enemy) and unblocked

def enemyToLeft(app, enemy):
    return (Enemy(enemy.row, enemy.col - 1) in app.enemyList)

def enemyToRight(app, enemy):
    return (Enemy(enemy.row, enemy.col + 1) in app.enemyList)

### Coin and enemy collision helper functions ###
def checkEnemyCollisions(app):
    bottomEdge = app.player.top + 2*app.cellHeight if app.player.poweredUp else app.player.top + app.cellHeight
    enemyHit = enemyCollides(app)
    if enemyHit != None:
        if app.player.dy > 0 and bottomEdge < (enemyHit[0] + 1) * app.cellHeight: #Jumped on enemy
            app.enemyHitSound.play()
            app.enemyList.remove(Enemy(*enemyHit))
            app.score += 200
            app.player.halfJump(app)
        else: #Ran into enemy
            if app.player.poweredUp: #If big, become small and remove the enemy
                app.powerDownSound.play()
                app.player.poweredUp = False
                app.enemyList.remove(Enemy(*enemyHit))
            else: #If small, lose the game
                app.bgMusic.pause()
                app.jumpSound.pause()
                app.lossSound.play(restart=True)
                app.gameOver = True

def enemyCollides(app):
    playerBottom = app.player.top + 2*app.cellHeight if app.player.poweredUp else app.player.top + app.cellHeight
    bottomRow = int(playerBottom//app.cellHeight)
    topRow = int(app.player.top//app.cellHeight)
    playerCol = int(app.player.left//app.cellWidth)
    if Enemy(bottomRow, playerCol) in app.enemyList:
        return (bottomRow, playerCol)
    elif Enemy(topRow, playerCol) in app.enemyList:
        return (topRow, playerCol)
    elif app.player.poweredUp and Enemy(topRow+1, playerCol) in app.enemyList:
        return (topRow+1, playerCol)
    else: return None

def checkCoinCollisions(app):
    coinHit = coinCollides(app, app.coinPositions)
    if coinHit != None:
        app.coinPositions.remove(coinHit)
        app.score += 100
        app.coinSound.play(restart=True)

def terrain_onKeyPress(app, key):
    if app.gameOver:
        if key == 'r':
            app.highScore = max(app.highScore, app.score)
            app.lossSound.pause()
            app.bgMusic.play(loop=True, restart=True)
            terrainReset(app)
        elif key == 'escape':
            app.highScore = max(app.highScore, app.score)
            setActiveScreen('start')
    else:
        if app.paused:
            if key == 'p':
                app.paused = False
            elif key == 'escape':
                setActiveScreen('start')
            elif key == 'r':
                terrainReset(app)
        else: 
            if key == 'p':
                app.paused = True
            elif key == 'right':
                app.movingRight = True
                app.scrollCounter = 0
                if not hittingBlock(app): # Scrolls anytime the player presses the right key;
                    scroll(app)           # This allows for slightly longer jumps when rapidly pressing right
                    app.player.fall(app)
            elif key == 'up':
                if onGround(app):
                    app.jumpSound.play(restart=True)
                    app.player.jump(app) 

def terrain_onKeyRelease(app, key):
    if not app.gameOver:
        if key == 'right':
            app.movingRight = False

# Terrain scrolling helper functions
def scroll(app):
    if app.currentPattern.length == 0:
        loadNewPattern(app)
    addNextCol(app)
    removeFirstCol(app) # Move the map left
    
    app.coinPositions = scrollCoins(app)
    app.enemyList = scrollEnemies(app)

    app.distance += 5

# Same deal as the collides() function; built to handle both enemies and coins,
# but now will no longer work for enemies
def scrollCoins(app):
    posList = sorted(app.coinPositions)
    newPos = []
    for row, col in posList:
        if col > 0: # Remove objects that scrolled offscreen
            newPos.append((row, col-1))
    app.drawables = app.powerBlocks + len(newPos)
    return set(newPos)

def scrollEnemies(app):
    newPos = []
    for enemy in app.enemyList:
        if enemy.col > 0:
            newPos.append(Enemy(enemy.row, enemy.col - 1, direction=enemy.direction, type=enemy.type))
    app.drawables = len(app.coinPositions) + app.powerBlocks + len(newPos)
    return newPos

def addNextCol(app):
    """
    Adds the next column of the current pattern plus an enemy or coin if applicable
    """
    if len(app.enemyList) < 2: # Random chance to spawn a flying koopa
        chanceValue = random.random()
        if chanceValue > .8:
            app.enemyList.append(Enemy(app.currentPatternRow - 3, 15, type='koopa'))
    if app.currentPattern.type == 'floor':
        addFloorCol(app)
        if app.currentPattern.length == app.currentPattern.startLength//2 and len(app.enemyList) < 2:
            app.enemyList.append(Enemy(app.currentPatternRow - 1, 15)) # Add goombas to flat terrain
            app.drawables += 1
    elif app.currentPattern.type == 'upstairs':
        addAscStairCol(app)
    elif app.currentPattern.type == 'downstairs':
        addDescStairCol(app)
    elif app.currentPattern.type == 'hole':
        addHoleCol(app)
    elif isinstance(app.currentPattern, Volcano):
        addVolcanoCol(app) 

    # Cap the number of enemies, coins, and powerup blocks at any given time for smoother performance
    if app.drawables < 3: 
        chanceValue = random.random()
        if app.powerBlocks == 0:
            if not isinstance(app.currentPattern, Volcano) and app.currentPattern.type != 'hole':
                if chanceValue > 0.9: # Spawn power blocks randomly
                    if app.player.poweredUp:
                        app.board[app.currentPatternRow - 5][15] = 'Power'
                    else:
                        app.board[app.currentPatternRow - 3][15] = 'Power'
                    app.powerBlocks += 1
                    app.drawables += 1
            elif chanceValue > 0.5:
                app.coinPositions.add((app.currentPatternRow-3, 15))
                app.drawables += 1
        elif chanceValue > 0.75:
                app.coinPositions.add((app.currentPatternRow-3, 15))
                app.drawables += 1

    app.currentPattern.length -= 1

############## TRANSITION SCREEN BEFORE BOSS FIGHT #############
def transition_onScreenActivate(app):
    app.bgMusic.play(restart=True)
    app.bgMusic.pause()
    app.transitionStage = 0

def transition_redrawAll(app):
    color = gradient('brown', 'maroon', start='center')
    drawRect(0, 0, app.width, app.height, fill=color, opacity=80)

    if app.transitionStage == 0:
        drawRect(app.width/2, app.height/2, app.width/2, app.height/6, align='center', fill='yellow', opacity=40, border='red')
        drawLabel("At last! You've made it to Bowser's lair.", app.width/2, app.height/2, fill='brown', size=25)

        drawLabel('(Click to continue)', 0.9*app.width, 0.9*app.height, size=16, fill='white')
    elif app.transitionStage == 1:
        drawRect(app.width/2, app.height/2, 0.35*app.width, app.height/6, align='center', fill='yellow', opacity=40, border='red')
        drawLabel("The fiend waits within.", app.width/2, app.height/2, fill='brown', size=30)

        drawRect(app.width/2, 0.75 * app.height, app.width/4, app.height/10, align='center', fill='yellow', opacity=40, border='red')
        drawLabel("Press space to enter.", app.width/2, 0.75 * app.height, fill='brown', size=20)

def transition_onKeyPress(app, key):
    if app.transitionStage == 1 and key == 'space':
        setActiveScreen('boss')

def transition_onMousePress(app, mouseX, mouseY):
    if app.transitionStage == 0:
        app.transitionStage = 1

########################## BOSS FIGHT #########################################################
def boss_onScreenActivate(app):
    app.bWidth = 800
    app.bHeight = int(0.75*app.bWidth) # 600 base
    app.width = 800
    app.height = int(0.75*app.width) # 600 base
    app.stepsPerSecond = 30
    app.bgMusic.pause()
    app.peachesBgMusic.play(loop=True)
    bossReset(app)

def bossReset(app):
    app.platformTop = (5/6)*app.height
    app.bplayer = BossPlayer(app.height/5, app.height/3, app.height/10) #Left, top, radius; r=60 in base settings
    app.boss = Boss((11/16)*app.width, app.platformTop - (5/32)*app.width, (5/32)*app.width) #Left, top, radius; r=125 in base settings
    app.gravity = Gravity(app)
    app.gameOver = False
    app.paused = False
    app.gameWin = False
    app.target = app.bplayer.x, app.bplayer.y
    app.introSteps = 0

def boss_redrawAll(app):
    drawRect(0, 0, app.width, app.height, fill='tan', opacity=60)
    drawRect(0, app.platformTop, app.width, app.height/12, fill='brown', border='black') #Platform
    drawRect(0, (11/12)*app.height, app.width, app.height/12, fill='red') #Lava

    drawFireballs(app)
    bossDrawPlayer(app)
    drawBoss(app)

    drawPlayerHealthBar(app)
    drawLabel('HP:', (30/800)*app.width, (85/600)*app.height, size=16, bold=True)

    drawBossHealthBar(app)
    drawLabel(f'Boss Health', (650/800)*app.width, (50/600)*app.height, size=20)

    if app.paused:
        drawPauseMenu(app)

    if app.gameWin:
        drawLabel('You win!', app.width/2, app.height/6, size=40, fill='green')
        drawLabel('Press Escape to return to menu', app.width/2, app.height/3, size=30)
    elif app.gameOver:
        drawLabel('Game Over!', app.width/2, app.height/6, size=40, fill='red')
        drawLabel('Press Escape to return to menu', app.width/2, app.height/3, size=30)

def boss_onKeyPress(app, key):
    if app.paused: #Pause menu
        if key == 'escape':
            app.peachesBgMusic.pause()
            setActiveScreen('start')
        elif key == 'r':
            bossReset(app)
        elif key == 'p':
            app.paused = False
    
    elif not (app.gameOver or app.gameWin): #In-game controls
        if key == 'p':
            app.paused = True
        elif key == 'left':
            app.bplayer.movingLeft = True
            app.bplayer.facingLeft = True
            app.bplayer.facingRight = False
        elif key == 'right':
            app.bplayer.movingRight = True
            app.bplayer.facingRight = True
            app.bplayer.facingLeft = False
        elif key == 'up' and onPlatform(app, app.bplayer):
            app.jumpSound.play(restart=True)
            app.gravity.playerJump(app)
    
    elif app.gameOver or app.gameWin: #Game end menu
        if key == 'escape':
            app.winMusic.pause()
            app.lossSound.pause()
            setActiveScreen('start')
        elif key == 'r':
            app.winMusic.pause()
            app.lossSound.pause()
            app.peachesBgMusic.play(loop=True, restart=True)
            bossReset(app)

def boss_onKeyRelease(app, key):
    if not(app.gameOver or app.gameWin):
        if key == 'left':
            app.bplayer.movingLeft = False
        elif key == 'right':
            app.bplayer.movingRight = False

def boss_onStep(app):
    if not(app.gameOver or app.gameWin) and not app.paused:
        if app.introSteps <= 48: #Entrance
            app.gravity.fall(app)
            app.introSteps += 1
        else:
            app.bplayer.move(app) #Player horizontal movement
            applyScreenBounds(app, app.bplayer)
            app.gravity.fall(app) #Player vertical movement

            if not app.boss.inAction: #Boss chooses a new action when it finishes its last one
                app.target = (app.bplayer.x, app.bplayer.y)
                app.boss.startX = app.boss.x
                app.boss.chooseAction(app, app.target)
                if app.boss.x < app.bplayer.x:
                    app.boss.facingRight = True
                    app.boss.facingLeft = False
                else:
                    app.boss.facingLeft = True
                    app.boss.facingRight = False
            app.boss.performAction(app, app.target)

            app.boss.fireballsMove(app)
            fireballHit = collidesWithFireball(app)
            if fireballHit != None:
                if app.bplayer.invincible == False:
                    app.playerHitSound.play()
                    app.bplayer.takeHit()
                app.boss.fireballs.remove(fireballHit)
            
            if collision(app.boss, app.bplayer, app.gravity) == 'boss hit player': #Checking if player ran into boss
                if app.bplayer.invincible == False:
                    app.bplayer.takeHit()
                    app.playerHitSound.play()
                    applyScreenBounds(app, app.bplayer)
                elif app.bplayer.invincible == True: #Stop player from moving into/through boss while invincible
                    if app.boss.x >= app.bplayer.x:
                        app.bplayer.x = app.boss.x - app.bplayer.r
                        applyScreenBounds(app, app.bplayer)
                    else:
                        app.bplayer.x = app.boss.x + app.boss.r
            elif collision(app.boss, app.bplayer, app.gravity) == 'player hit boss': #If player jumps on boss
                if app.boss.invincible == False:
                    app.boss.takeHit(app.bplayer)
                    app.bossHitSound.play()
                elif app.boss.invincible == True: #Stop player from falling into boss
                    if app.boss.x <= app.bplayer.x:
                        app.bplayer.x = app.boss.x - app.bplayer.r
                        applyScreenBounds(app, app.bplayer)
                    else:
                        app.bplayer.x = app.boss.x + app.boss.r
                        applyScreenBounds(app, app.bplayer)

            if app.bplayer.invincible == True: #Wind down player and boss invincibility timers
                app.bplayer.invincibilityCounter -= 1
                if app.bplayer.invincibilityCounter == 0:
                    app.bplayer.invincible = False
            if app.boss.invincible == True:
                app.boss.invincibilityCounter -= 1
                if app.boss.invincibilityCounter == 0:
                    app.boss.invincible = False
            
            if app.boss.lives <= 0:
                app.peachesBgMusic.play(restart=True) #Guarantees a stop on the pause() call
                app.peachesBgMusic.pause()
                app.winMusic.play()
                app.gameWin = True
            
            elif app.bplayer.lives == 0:
                app.gameOver = True
                app.peachesBgMusic.play(restart=True) #Guarantees a stop on the pause() call
                app.peachesBgMusic.pause()
                app.lossSound.play(restart=True)

def main():
    runAppWithScreens(initialScreen='start')

main()