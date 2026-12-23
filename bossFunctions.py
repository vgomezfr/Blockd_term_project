from cmu_graphics import *
import random, copy

class Boss:
    def __init__(self, x, y, r):
        self.x = x
        self.y = y
        self.r = r
        self.health = 100
        self.actions = [ ('move forward', 60), ('stop', 30), ('move back', 30), ('fireball', 30),
                         ('swipe', 60), ('jump', 90), ('run forward', 30) ] # (Action, action duration) pairs
        self.startX = x
        self.currentAction = None
        self.actionSteps = 0
        self.actionLength = None
        self.inAction = False
        self.lives = 10
        self.invincible = False
        self.invincibilityCounter = 0
        self.facingLeft = True
        self.facingRight = False
        self.fireballs = []
    
    def chooseAction(self, app, target):
        self.currentAction, self.actionLength = self.chooseValidAction(app, target)
    
    def chooseValidAction(self, app, target):
        targetX, _ = target
        validActions = copy.copy(self.actions)

        if self.x == app.width - self.r or self.x == 0: # Don't back up when on the wall
            validActions.remove(('move back', 30))

        if self.lives > 3: # Boss gains more aggressive actions as his health gets lower
            validActions.remove(('run forward', 30))
        if self.lives >= 5: 
            validActions.remove(('swipe', 60))
        if self.lives > 7:
            validActions.remove(('jump', 90))
        
        if abs(self.x - targetX) > 300: # Boss is basically aggressive; will pursue the player if far away
            if ('move back', 30) in validActions:
                validActions.remove(('move back', 30))
            validActions.remove(('stop', 30))
            if ('swipe', 60) in validActions:
                validActions.remove(('swipe', 60))
        
        if len(self.fireballs) >= 2:
            validActions.remove(('fireball', 30))
        
        if self.lives <= 3: # Boss gets more aggressive when on very low health
            if ('move back', 30) in validActions:
                validActions.remove(('move back', 30))
            if ('stop', 30) in validActions:
                validActions.remove(('stop', 30))
            validActions.remove(('move forward', 60))
            

        index = random.randrange(len(validActions))
        return validActions[index]

    def performAction(self, app, target):
        self.inAction = True
        self.actionSteps += 1

        if self.currentAction == 'move forward':
            self.moveToTarget(target, 3)
        
        elif self.currentAction == 'run forward':
            self.moveToTarget(target, 5)

        elif self.currentAction == 'move back':
            self.moveAwayFromTarget(target, 3)

        elif self.currentAction == 'stop':
            self.stop()
        
        elif self.currentAction == 'swipe':
            if self.actionSteps <= 10:
                self.moveToTarget(target, 12)
            elif self.actionSteps <= 20:
                self.moveAwayFromTarget(target, 12)
            # else: do nothing - this is rest time and an opportunity for player to attack
        
        elif self.currentAction == 'jump': #Phase 1: rise up, phase2: fall down
            targetX, _ = target
            distanceToPlayer = abs(self.startX - targetX)
            if self.actionSteps <= 20:
                self.y -= 10
                self.moveToTarget(target, distanceToPlayer/20)
            elif self.actionSteps <= 60:
                self.y += 5
            # else: do nothing; rest time
        
        elif self.currentAction == 'fireball':
            if self.actionSteps == 10:
                self.shootFireball(target)
            # else: do nothing; rest time

        applyScreenBounds(app, self)
        
        if self.actionSteps == self.actionLength:
            self.actionSteps = 0
            self.inAction = False
    
    def moveToTarget(self, target, speed):
        targetX, _ = target
        if targetX > self.x:
            self.x += speed
        elif targetX < self.x:
            self.x -= speed
    
    def moveAwayFromTarget(self, target, speed):
        targetX, _ = target
        if targetX > self.x:
            self.x -= speed
        elif targetX < self.x:
            self.x += speed
    
    def stop(self):
        pass

    def shootFireball(self, target):
        targetX, _ = target
        direction = 'left' if targetX <= self.x else 'right'
        self.createFireball(direction)
    
    def createFireball(self, direction):
        if direction == 'left':
            self.fireballs.append((self.x - 10, self.y + self.r/2, 15, -1)) # Spawn a fireball going left
        else:
            self.fireballs.append((self.x + self.r + 10, self.y + self.r/2, 15, +1)) # Spawn a fireball going right
    
    def fireballsMove(self, app):
        newFireballsList = []
        for ballX, ballY, ballR, direction in self.fireballs:
            newBallX = ballX + direction * 5
            if 0 <= newBallX <= app.width: # Drop fireballs that move offscreen
                newFireballsList.append((newBallX, ballY, ballR, direction))
        self.fireballs = newFireballsList
    
    def takeHit(self, player):
        self.lives -= 1
        if self.x >= player.x:
            self.x += 200
        else:
            self.x -= 200
        self.invincible = True
        self.invincibilityCounter = 60

class BossPlayer:
    def __init__(self, x, y, r):
        self.x = x
        self.y = y
        self.r = r
        self.lives = 5
        self.movingLeft = False
        self.movingRight = False
        self.invincible = False
        self.invincibilityCounter = 0
        self.facingLeft = False
        self.facingRight = True

    def move(self, app):
        if self.movingLeft:
            self.x -= (6/800)*app.width
        if self.movingRight:
            self.x += (6/800)*app.width
    
    def takeHit(self):
        self.lives -= 1
        self.invincible = True
        self.invincibilityCounter = 120 # Applies an invincibility period

class Gravity:
    def __init__(self, app):
        self.grav = (0.7/600)*app.height
        self.dy = 0

    def fall(self, app):
        self.dy += self.grav
        app.bplayer.y += self.dy
        applyScreenBounds(app, app.bplayer)

        if app.bplayer.y + app.bplayer.r >= (5/6)*app.height: # Land player on platform
            app.bplayer.y = (5/6)*app.height - app.bplayer.r
            self.dy = 0
    
    def playerJump(self, app):
        self.dy = (-16/600)*app.height

def drawPauseMenu(app):
    drawRect(0, 0, app.width, app.height, fill='black', opacity=70) # Gray out the screen

    drawRect(app.width/2, app.height/10, app.width/4, app.height/15, align='center',
                fill='gold', border='darkRed', opacity=50)
    drawLabel('Paused', app.width/2, app.height/10, size=30, fill='darkRed')

    drawRect(app.width/2, app.height/2, 0.4*app.width, app.height/15, align='center',
                fill='gold', border='darkRed', opacity=50)
    drawLabel('Press p to unpause', app.width/2, app.height/2, size=30, fill='darkRed')

    drawRect(app.width/2, 0.6 * app.height, 0.7*app.width, app.height/15, align='center',
                fill='gold', border='darkRed', opacity=50)
    drawLabel('Press Escape to return to main menu', app.width/2, 0.6 * app.height, size=30, fill='darkRed')

    drawRect(app.width/2, 0.7 * app.height, 0.3*app.width, app.height/15, align='center',
                fill='gold', border='darkRed', opacity=50)
    drawLabel('Press r to restart', app.width/2, 0.7*app.height, size=30, fill='darkRed')

def drawPlayerHealthBar(app):
    drawRect((50/800)*app.width, app.height/8, app.width/8, (20/600)*app.height, fill=None, border='black')
    if app.bplayer.lives != 0:
        drawRect((52/800)*app.width, app.height/8 + (2/600)*app.height, 
                 (96/800)*app.width * 0.2 * app.bplayer.lives, (16/600)*app.height, fill='green')

def drawBossHealthBar(app):
    drawRect((550/800)*app.width, app.height/8, app.width/4, app.height/30, fill=None, border='black')
    if app.boss.lives != 0:
        drawRect((552/800)*app.width, app.height/8 + (2/600)*app.height, 
                 (196/800)*app.width * 0.1 * app.boss.lives, (16/600)*app.height, fill='red')

def bossDrawPlayer(app):
    drawRect(app.bplayer.x, app.bplayer.y, app.bplayer.r, app.bplayer.r, fill='tan', opacity=40)
    if app.bplayer.invincible:
        drawRect(app.bplayer.x, app.bplayer.y, app.bplayer.r, app.bplayer.r, fill='blue', opacity=20)
    if app.bplayer.facingLeft:
        if onPlatform(app, app.bplayer):
            drawImage(app.leftPlayerImage, app.bplayer.x, app.bplayer.y,
                width=app.bplayer.r, height=app.bplayer.r)
        else:
            drawImage(app.leftJumpImage, app.bplayer.x, app.bplayer.y,
                width=app.bplayer.r, height=app.bplayer.r)
    else:
        if onPlatform(app, app.bplayer):
            drawImage(app.rightPlayerImage, app.bplayer.x, app.bplayer.y, 
                width=app.bplayer.r, height=app.bplayer.r)
        else:
            drawImage(app.jumpImage, app.bplayer.x, app.bplayer.y, 
                width=app.bplayer.r, height=app.bplayer.r)

def drawBoss(app):
    if app.boss.invincible:
        drawRect(app.boss.x, app.boss.y, app.boss.r, app.boss.r, fill='purple', opacity=10)
    if app.boss.facingRight:
        drawImage(app.rightBossImage, app.boss.x, app.boss.y, width=app.boss.r, height=app.boss.r)
    else:
        drawImage(app.leftBossImage, app.boss.x, app.boss.y, width=app.boss.r, height=app.boss.r)

def drawFireballs(app):
    for ballX, ballY, ballR, direction in app.boss.fireballs:
        drawImage(app.fireballImage, ballX, ballY, align='center', width=ballR*2, height=ballR*2)

def collision(boss, player, gravity):
    if boss.x < player.x: # Boss is on the left
        if boss.x + boss.r >= player.x: # Boss right and player left overlap
            if ((boss.y <= player.y + player.r < boss.y + boss.r) and 
                 (player.x <= boss.x + 0.9 * boss.r)):
                return 'player hit boss'
            elif ((boss.y <= player.y + player.r <= boss.y + boss.r) or 
                  (player.y <= boss.y + boss.r <= player.y + player.r)):
                return 'boss hit player'
        else:
            return None
    
    elif boss.x > player.x: # Boss is on the right
        if boss.x <= player.x + player.r: # Boss left and player right overlap
            if ((boss.y <= player.y + player.r < boss.y + boss.r) and 
                (player.x + player.r >= boss.x + 0.1 * boss.r)):
                return 'player hit boss'
            elif ((boss.y <= player.y + player.r <= boss.y + boss.r) or 
                  (player.y <= boss.y + boss.r <= player.y + player.r)):
                return 'boss hit player'
        else:
            return None

    else: # Both are at the same x-value
        if player.y <= boss.y + boss.r <= player.y + player.r:
            return 'boss hit player'
        elif boss.y <= player.y + player.r <= boss.y + boss.r:
            return 'player hit boss' if gravity.dy >= 0 else 'boss hit player'

def collidesWithFireball(app):
    playerBottom = app.bplayer.y + app.bplayer.r
    playerRight = app.bplayer.x + app.bplayer.r
    for ballX, ballY, ballR, direction in app.boss.fireballs:
        ballLeft = ballX - ballR
        ballRight = ballX + ballR
        ballTop = ballY - ballR 
        ballBottom = ballY + ballR
        if (ballLeft <= playerRight <= ballRight or ballLeft <= app.bplayer.x <= ballRight): # Horizontally overlap
            if ballTop <= playerBottom <= ballBottom: # Player is partially above fireball
                return ballX, ballY, ballR, direction
            elif playerBottom <= ballBottom and ballTop <= app.bplayer.y: # Fireball hits straight-on
                return ballX, ballY, ballR, direction
            elif ballTop <= app.bplayer.y <= ballBottom: # Player is partially below fireball
                return ballX, ballY, ballR, direction
        return None    

def applyScreenBounds(app, char):
    if char.x + char.r >= app.width: # Right wall
        char.x = app.width - char.r
    elif char.x <= 0: # Left wall
        char.x = 0

def onPlatform(app, char):
    return (app.platformTop <= char.y + char.r <= app.platformTop + app.height/12)
