from cmu_graphics import *
import random, copy

class Player:
    def __init__(self, left, top):
        self.left = left
        self.top = top
        self.dy = 0
        self.poweredUp = False

    def fall(self, app):
        playerBottom = self.top + 2*app.cellHeight if self.poweredUp else self.top + app.cellHeight
        if playerBottom >= app.height: # End the game if player is off map
            app.jumpSound.pause()
            app.bgMusic.pause()
            app.lossSound.play(restart=True)
            app.gameOver = True
    
        if not onGround(app):
            if blockAbove(app) != None:
                if blockAbove(app) == 'Power':
                    removePowerBlock(app)
                    self.gainPowerUp(app)
                self.dy = 0
                bottomRow = int((playerBottom) // app.cellHeight)
                self.top = bottomRow * app.cellHeight
            else:
                self.dy += 0.6 * (app.height / 400) #Gravity value changes to fit screen size
                self.top += self.dy
                if playerBottom >= app.height: #End game if fell off map
                    app.bgMusic.pause()
                    app.lossSound.play(restart=True)
                    app.gameOver = True
                elif onGround(app): #Don't fall through the ground
                    land(app)
        elif onGround(app) and self.dy < 0: #Jumping off of the ground
            self.dy += 0.6 * (app.height / 400) #Gravity value
            self.top += self.dy

    def jump(self, app):
        self.dy = -10 * (app.height / 400) - 1 #Allows player to jump over 2 stacked blocks
    
    def halfJump(self, app):
        self.dy = -5 * (app.height/400) - 1
    
    def gainPowerUp(self, app):
        if self.poweredUp:
            app.score += 400
        else:
            app.powerUpSound.play()
            self.poweredUp = True
            self.top -= app.cellHeight

class Enemy:
    def __init__(self, row, col, direction='left', type='goomba'): 
        self.row = row
        self.col = col
        self.direction = direction
        self.type = type
    
    def __eq__(self, other):
        return isinstance(other, Enemy) and self.row == other.row and self.col == other.col

class Pattern:
    def __init__(self, type, length, height):
        self.type = type
        self.length = length
        self.startLength = length
        self.startHeight = height

class Volcano(Pattern):
    def __init__(self, type, length, height):
        super().__init__(type, length, height)
        self.origLength = length
        self.segmentStartLength = None

# Drawing helper functions
def drawScreen(app): # Adaptation of 'drawBoard' from CS Academy
    for row in range(app.rows):
        for col in range(app.cols):
            if app.board[row][col] == 'Block':
                drawImage(app.brickImage, col * app.cellWidth, row * app.cellHeight,
                          width=app.cellWidth, height=app.cellHeight)
            elif app.board[row][col] == 'Power':
                drawImage(app.powerBlockImage, col * app.cellWidth, row * app.cellHeight,
                          width=app.cellWidth, height=app.cellHeight)
            else:
                drawCell(app, row, col, 'cyan', 70)

def drawCell(app, row, col, color, opc): # From CS Academy
    cellLeft, cellTop = getCellLeftTop(app, row, col)
    drawRect(cellLeft, cellTop, app.cellWidth, app.cellHeight,
             fill=color, opacity=opc)

def getCellLeftTop(app, row, col): # From CS Academy
    cellLeft = app.boardLeft + col * app.cellWidth
    cellTop = app.boardTop + row * app.cellHeight
    return (cellLeft, cellTop)

def drawPlayer(app):
    if not app.gameOver:
        if app.player.poweredUp == False:
            if not onGround(app):
                drawImage(app.jumpImage, app.player.left, app.player.top, width=app.cellWidth, height=app.cellHeight)
            else:
                drawImage(app.playerImage, app.player.left, app.player.top, width=app.cellWidth, height=app.cellHeight)
        if app.player.poweredUp:
            if not onGround(app):
                drawImage(app.bigJumpImage, app.player.left, app.player.top, width=app.cellWidth, height=2*app.cellHeight)
            else:
                drawImage(app.bigImage, app.player.left, app.player.top, width=app.cellWidth, height=2*app.cellHeight)

def drawEnemies(app):
    for enemy in app.enemyList:
        if enemy.type == 'koopa':
            drawImage(app.koopaImage, enemy.col*app.cellWidth, enemy.row*app.cellHeight, 
                  width=app.cellWidth, height=app.cellHeight)
        else:
            drawImage(app.goombaImage, enemy.col*app.cellWidth, enemy.row*app.cellHeight, 
                width=app.cellWidth, height=app.cellHeight)

def drawCoins(app):
    for row, col in app.coinPositions:
        drawImage(app.coinImage, col * app.cellWidth, row * app.cellHeight, 
                  width=app.cellWidth, height=app.cellHeight)

def drawProgressBar(app):
    drawRect((50/900)*app.width, (10/600)*app.height, 0.4*app.width, (35/600)*app.height, fill='white', border='brown', borderWidth=3)
    completion = app.distance/1000
    if completion != 0:
        drawRect((53/900)*app.width, (13/600)*app.height, 0.99*int(completion * 0.4*app.width), (29/600)*app.height,
                  fill='gold') # Fills in the progress bar as the player advances
    
    drawImage(app.bowserHeadImage, (370/900)*app.width, (2/600)*app.height, width=(50/900)*app.width, height=(50/900)*app.width)

### Player position-determining helper functions
def hittingBlock(app): # Returns True if there is a block stopping rightward movement
    playerCol = app.player.left // app.cellWidth # Player's horizontal position is fixed
    topRow = int(app.player.top // app.cellHeight) 
    playerBottom = app.player.top + 2*app.cellHeight if app.player.poweredUp else app.player.top + app.cellHeight
    bottomRow = int(playerBottom//app.cellHeight)
    # If player character is between two cells, this gives the row of the top cell
    
    # Grounded case (perfectly inside a cell)
    if app.player.top % app.cellHeight == 0:
        if app.player.poweredUp:
            return ((app.board[topRow][playerCol+1] == 'Block') or (app.board[topRow+1][playerCol+1] == 'Block') or
                    (app.board[topRow][playerCol+1] == 'Power') or (app.board[topRow+1][playerCol+1] == 'Power'))
        else:
            return (app.board[topRow][playerCol+1] == 'Block' or app.board[topRow][playerCol] == 'Power')
    
    # Jumping/falling case
    else:
        if (app.board[topRow][playerCol+1] == 'Block' or app.board[topRow+1][playerCol+1] == 'Block' or 
            app.board[topRow][playerCol+1] == 'Power' or app.board[topRow+1][playerCol+1] == 'Power'): #Bottom hitting a block
            return True
        elif app.player.poweredUp:
            return (app.board[bottomRow][playerCol+1] == 'Block' or app.board[bottomRow][playerCol+1] == 'Power')

def blockAbove(app): # Tells if there is a block above the player
    playerCol = app.player.left // app.cellWidth
    topRow = int(app.player.top // app.cellHeight)
    if app.board[topRow][playerCol] == 'Block': return 'Block'
    elif app.board[topRow][playerCol] == 'Power': return 'Power'
    else: return None

def onGround(app):
    bottomEdge = app.player.top + 2*app.cellHeight if app.player.poweredUp else app.player.top + app.cellHeight 
    bottomRow = int(bottomEdge // app.cellHeight)
    playerCol = app.player.left // app.cellWidth
    if bottomEdge >= app.height: # Added to deal with bug involving big mario not falling offscreen correctly
        return False
    return (app.board[bottomRow][playerCol] == 'Block' or app.board[bottomRow][playerCol] == 'Power')

def land(app): # Stops the player from falling through blocks
    topRow = int(app.player.top//app.cellHeight)
    app.player.top = topRow * app.cellHeight
    app.player.dy = 0

def isGroundToLeft(app, enemy):
    return app.board[enemy.row + 1][enemy.col-1] == 'Block'

def isGroundToRight(app, enemy):
    return app.board[enemy.row + 1][enemy.col+1] == 'Block'

def isBlockedLeft(app, enemy):
    return (app.board[enemy.row][enemy.col - 1] == 'Block' or app.board[enemy.row][enemy.col - 1] == 'Power')

def isBlockedRight(app, enemy):
    return (app.board[enemy.row][enemy.col + 1] == 'Block' or app.board[enemy.row][enemy.col + 1] == 'Power')

def coinCollides(app, positions): # Was part the same function as enemyCollides; broken up by Enemy class
    playerBottom = app.player.top + 2*app.cellHeight if app.player.poweredUp else app.player.top + app.cellHeight
    bottomRow = int(playerBottom//app.cellHeight)
    topRow = int(app.player.top//app.cellHeight)
    playerCol = app.player.left//app.cellWidth

    if (bottomRow, playerCol) in positions:
        return (bottomRow, playerCol)
    elif (topRow, playerCol) in positions:
        return (topRow, playerCol)
    elif app.player.poweredUp and (topRow+1, playerCol) in positions: 
        # If the player is powered up, a coin could be fully inside
        return (topRow+1, playerCol)
    else: return None

### Terrain Generation functions ####
def loadNewPattern(app):
    newType, newLength = findValidTypeAndLength(app)
    if newType == 'volcano':
        app.currentPattern = Volcano('volcano', newLength, app.currentPatternRow)
    else:
        app.currentPattern = Pattern(newType, newLength, app.currentPatternRow)

def findValidTypeAndLength(app): # Restricts next pattern to legal choices
    app.currentPatternRow = findFloorRow(app)

    validPatterns = copy.copy(app.patterns)
    if app.currentPatternRow <= 4:
        validPatterns.remove('upstairs')
        validPatterns.remove('volcano')
    elif app.currentPatternRow >= app.rows - 2:
        validPatterns.remove('downstairs')
    
    if app.currentPattern.type == 'hole':
        validPatterns.remove('hole')

    index = random.randrange(len(validPatterns))
    newType = validPatterns[index]

    newLength = assignLength(app, newType)

    return newType, newLength

def assignLength(app, type):
    if type == 'upstairs' or type == 'downstairs':
        if type == 'upstairs':
            maxRow = 4
            openRows = app.currentPatternRow - maxRow
        else: # type == 'downstairs'
            minRow = app.rows - 1 
            openRows = minRow - app.currentPatternRow
        if openRows <= 2:
            length = openRows
        else:
            length = random.randrange(2, openRows)
    elif type == 'floor':
        length = random.randrange(1, 5)
    elif type == 'hole':
        length = random.randrange(1, 3)
    elif type == 'volcano':
        length = 5
    return length

def findFloorRow(app): # Finds the level of the most recent, highest block (passes holes)
    for col in range(app.cols-1, -1, -1):
        for row in range(len(app.board)):
            if app.board[row][col] == 'Block':
                return row

def addFloorCol(app):
    for row in range(app.rows):
        if row >= app.currentPatternRow:
            app.board[row].append('Block')
        else:
            app.board[row].append(None)

def addAscStairCol(app): # Write similarly to addDescStairCol
    stairHeight = app.currentPattern.startHeight - (app.currentPattern.startLength - app.currentPattern.length)
    for row in range(app.rows):
        if row >= stairHeight:
            app.board[row].append('Block')

        else:
            app.board[row].append(None)
    # Updates while building to make power blocks spawn at correct height
    app.currentPatternRow = stairHeight 

def addDescStairCol(app):
    stairHeight = app.currentPattern.startHeight + (app.currentPattern.startLength - app.currentPattern.length)
    for row in range(app.rows):
        if row >= stairHeight:
            app.board[row].append('Block')
        else:
            app.board[row].append(None)
    # Updates while building to make power blocks spawn at correct height
    app.currentPatternRow = stairHeight 

def addVolcanoCol(app):
    if (app.currentPattern.origLength == app.currentPattern.startLength and
        (app.currentPattern.startLength - app.currentPattern.length) <= 1):
        addAscStairCol(app)
    elif (app.currentPattern.origLength == app.currentPattern.startLength and 
          (app.currentPattern.startLength - app.currentPattern.length) == 2):
        addHoleCol(app)
    else:
        if (app.currentPattern.startLength - app.currentPattern.length) == 3:
            app.currentPattern.startHeight = findFloorRow(app)
            app.currentPattern.startLength -= 3
        addDescStairCol(app)
    
def addHoleCol(app):
    for row in range(app.rows):
        app.board[row].append(None)

def removeFirstCol(app):
    for row in range(app.rows):
        v = app.board[row].pop(0)
        if v == 'Power':
            app.powerBlocks -= 1
            app.drawables -= 1

def removePowerBlock(app):
    playerCol = app.player.left // app.cellWidth
    topRow = int(app.player.top // app.cellHeight)
    app.board[topRow][playerCol] = None
    app.powerBlocks -= 1
    app.drawables -= 1
