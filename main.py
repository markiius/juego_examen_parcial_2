import pygame
import constantes as ks
from players import Player
from enemy import Enemy
from advanced_enemy import AdvancedEnemy
from weapons import Weapon, Bullet
from mapa import MapaTiled             #######
import random

pygame.init()
pygame.mixer.init()

window = pygame.display.set_mode((ks.WIDTH_WINDOW, ks.HIGH_WINDOW))

# Crear el mapa #######
mapa = MapaTiled(
    "assets/tiles/escenario2.tmx",         #archivo_tmx
    "assets/tiles/Dungeon_Tileset.tsx",   #archivo_tsx
    "assets/tiles/Dungeon_Tileset.png"    #imagen_tileset
)


pygame.display.set_caption("Primer videojuego")

font = pygame.font.SysFont(None, 36)

sound_shoot = pygame.mixer.Sound("assets/sounds/shoot.mp3")
sound_explosion = pygame.mixer.Sound("assets/sounds/explosion.mp3")
sound_victory = pygame.mixer.Sound("assets/sounds/victory.mp3")
sound_death = pygame.mixer.Sound("assets/sounds/dead.mp3")


Player_1 = Player(x=400, y=300)
Gun = Weapon()

pad = 20
half_w = ks.WIDTH_WINDOW // 2
half_h = ks.HIGH_WINDOW // 2

enemies = []

# enemigos iniciales (igual que antes)
e1 = Enemy(x=pad, y=pad, patrol_x_range=(pad, half_w - pad), patrol_y_range=(pad, half_h - pad), mode_interval=4000, mode_offset=0)
enemies.append(e1)

e2 = Enemy(x=ks.WIDTH_WINDOW - pad, y=pad, patrol_x_range=(half_w + pad, ks.WIDTH_WINDOW - pad), patrol_y_range=(pad, half_h - pad), mode_interval=4000, mode_offset=600)
enemies.append(e2)

e3 = Enemy(x=pad, y=ks.HIGH_WINDOW - pad, patrol_x_range=(pad, half_w - pad), patrol_y_range=(half_h + pad, ks.HIGH_WINDOW - pad), mode_interval=4000, mode_offset=1200)
enemies.append(e3)

e4 = Enemy(x=ks.WIDTH_WINDOW - pad, y=ks.HIGH_WINDOW - pad, patrol_x_range=(half_w + pad, ks.WIDTH_WINDOW - pad), patrol_y_range=(half_h + pad, ks.HIGH_WINDOW - pad), mode_interval=4000, mode_offset=1800)
enemies.append(e4)

# Add an advanced enemy
advanced_enemy = AdvancedEnemy(x=ks.WIDTH_WINDOW//2, y=ks.HIGH_WINDOW//2)
enemies.append(advanced_enemy)

balas = []

mover_arriba = False
mover_abajo = False
mover_derecha = False
mover_izquierda = False

reloj = pygame.time.Clock()

score = 0
total_eliminados = 0
max_en_pantalla = 4
total_para_victoria = 10
victoria = False
game_over = False
# Tiempo de inicio para controlar el delay de disparo de los enemigos
start_time = pygame.time.get_ticks()
shooting_delay_ms = 60_000  # 1 minuto
shooting_enabled = False
# Rect del botón "Volver a jugar" (se actualizará cada frame cuando se muestre)
play_again_rect = None

# Función para crear enemigo (igual)
def crear_enemigo():
    cuadrante = random.choice(["TL", "TR", "BL", "BR"])
    pad = 40
    half_w = ks.WIDTH_WINDOW // 2
    half_h = ks.HIGH_WINDOW // 2

    if cuadrante == "TL":
        return Enemy(x=random.randint(pad, half_w - pad), y=random.randint(pad, half_h - pad), patrol_x_range=(pad, half_w - pad), patrol_y_range=(pad, half_h - pad), mode_offset=random.randint(0, 2000))
    elif cuadrante == "TR":
        return Enemy(x=random.randint(half_w + pad, ks.WIDTH_WINDOW - pad), y=random.randint(pad, half_h - pad), patrol_x_range=(half_w + pad, ks.WIDTH_WINDOW - pad), patrol_y_range=(pad, half_h - pad), mode_offset=random.randint(0, 2000))
    elif cuadrante == "BL":
        return Enemy(x=random.randint(pad, half_w - pad), y=random.randint(half_h + pad, ks.HIGH_WINDOW - pad), patrol_x_range=(pad, half_w - pad), patrol_y_range=(half_h + pad, ks.HIGH_WINDOW - pad), mode_offset=random.randint(0, 2000))
    else:
        return Enemy(x=random.randint(half_w + pad, ks.WIDTH_WINDOW - pad), y=random.randint(half_h + pad, ks.HIGH_WINDOW - pad), patrol_x_range=(half_w + pad, ks.WIDTH_WINDOW - pad), patrol_y_range=(half_h + pad, ks.HIGH_WINDOW - pad), mode_offset=random.randint(0, 2000))


def reset_game():
    """Reinicia el estado del juego a su estado inicial.
    Se recrean player, arma, lista de enemigos, balas y contadores.
    """
    global Player_1, Gun, enemies, balas, mover_arriba, mover_abajo, mover_derecha, mover_izquierda
    global score, total_eliminados, victoria, game_over, start_time, shooting_enabled

    Player_1 = Player(x=400, y=300)
    Gun = Weapon()

    # recrear enemigos de esquina + advanced enemy
    enemies = []
    e1 = Enemy(x=pad, y=pad, patrol_x_range=(pad, half_w - pad), patrol_y_range=(pad, half_h - pad), mode_interval=4000, mode_offset=0)
    enemies.append(e1)
    e2 = Enemy(x=ks.WIDTH_WINDOW - pad, y=pad, patrol_x_range=(half_w + pad, ks.WIDTH_WINDOW - pad), patrol_y_range=(pad, half_h - pad), mode_interval=4000, mode_offset=600)
    enemies.append(e2)
    e3 = Enemy(x=pad, y=ks.HIGH_WINDOW - pad, patrol_x_range=(pad, half_w - pad), patrol_y_range=(half_h + pad, ks.HIGH_WINDOW - pad), mode_interval=4000, mode_offset=1200)
    enemies.append(e3)
    e4 = Enemy(x=ks.WIDTH_WINDOW - pad, y=ks.HIGH_WINDOW - pad, patrol_x_range=(half_w + pad, ks.WIDTH_WINDOW - pad), patrol_y_range=(half_h + pad, ks.HIGH_WINDOW - pad), mode_interval=4000, mode_offset=1800)
    enemies.append(e4)
    advanced_enemy = AdvancedEnemy(x=ks.WIDTH_WINDOW//2, y=ks.HIGH_WINDOW//2)
    enemies.append(advanced_enemy)

    # agregar enemigos aleatorios como al inicio
    for _ in range(max_en_pantalla):
        enemies.append(crear_enemigo())

    balas = []
    mover_arriba = mover_abajo = mover_derecha = mover_izquierda = False
    score = 0
    total_eliminados = 0
    victoria = False
    game_over = False
    start_time = pygame.time.get_ticks()
    shooting_enabled = False

for _ in range(max_en_pantalla):
    enemies.append(crear_enemigo())

run = True

while run:
    reloj.tick(ks.FPS)

    # actualizar si ya pasa el tiempo para que los enemigos empiecen a disparar
    if not shooting_enabled:
        if pygame.time.get_ticks() - start_time >= shooting_delay_ms:
            shooting_enabled = True

    delta_x = 0
    delta_y = 0

    if mover_arriba:
        delta_y = -ks.VELOCIDAD
    if mover_abajo:
        delta_y = ks.VELOCIDAD
    if mover_derecha:
        delta_x = ks.VELOCIDAD
    if mover_izquierda:
        delta_x = -ks.VELOCIDAD

   
    # Si el juego terminó o hay victoria, TODO: congelar movimiento
    frozen = game_over or victoria
    if not frozen:
        Player_1.movimiento_con_colisiones(delta_x, delta_y, mapa)
    
    window.fill(ks.COLOR_FONDO)  ######
    mapa.dibujar(window)         ###### 

    Player_1.dibujar(interfaz=window)

    Gun.update(Player_1)
    Gun.dibujar(window)

    #Mover al Enemigo
    for e in enemies:
        if isinstance(e, AdvancedEnemy):
            # advanced enemy respects shooting_allowed and frozen flags
            e.dibujar(superficie=window, player=Player_1, shooting_allowed=shooting_enabled, frozen=frozen)
        else:
            # base enemy can be frozen
            e.dibujar(superficie=window, frozen=frozen)

        # Check for collision with player (only if not frozen)
        if not frozen and e.rect.colliderect(Player_1.rect):
            sound_death.play()
            game_over = True

        # Check for advanced enemy bullet collision with player (only if not frozen)
        if isinstance(e, AdvancedEnemy) and not frozen:
            for bullet_e in e.bullets[:]:
                if bullet_e.rect.colliderect(Player_1.rect):
                    sound_death.play()
                    game_over = True
                    break
    
    #### Dibujar balas  ####
    for bullet in balas[:]:
        # Si el juego está congelado, las balas no se mueven ni colisionan
        if not frozen:
            bullet.update()
        bullet.dibujar(window)
        # Solo comprobar colisiones si no está congelado
        if not frozen:
            for e in enemies[:]:
                if bullet.rect.colliderect(e.rect):
                    try:
                        sound_explosion.play()
                        balas.remove(bullet)
                        enemies.remove(e)
                        score += 100
                        total_eliminados += 1
                    except ValueError:
                        pass
                    break

    # Mantener 4 enemigos activos hasta que se hayan eliminado 5
    if len(enemies) < max_en_pantalla and total_eliminados < 5:
        enemies.append(crear_enemigo())

    # Después de 5 eliminaciones, reducir generación (máximo 4 activos)
    if 5 <= total_eliminados < total_para_victoria and len(enemies) < max_en_pantalla:
        # Se puede permitir regenerar hasta alcanzar 10 enemigos totales
        if total_eliminados + len(enemies) < total_para_victoria:
            enemies.append(crear_enemigo())

    # Verificar victoria
    if total_eliminados >= total_para_victoria and not victoria:
        victoria = True
        enemies.clear()
        sound_victory.play()


    #### HUD: puntuación y enemigos restantes ####
    texto_score = font.render(f"Puntuación: {score}", True, (255, 255, 0))
    texto_enemigos = font.render(f"Enemigos restantes: {len(enemies)}", True, (255, 0, 255))
    texto_kills = font.render(f"Eliminados: {total_eliminados}/{total_para_victoria}", True, (255, 255, 255))  #aaa
    window.blit(texto_score, (10, 10))      #
    window.blit(texto_enemigos, (10, 40))   #
    window.blit(texto_kills, (10, 70))              #aaa

    # Comprobación de victoria o derrota
    play_again_rect = None
    if victoria:
        texto_victoria = font.render("¡VICTORIA! Todos los enemigos eliminados.", True, (255, 255, 0))
        window.blit(texto_victoria, (ks.WIDTH_WINDOW // 2 - 250, ks.HIGH_WINDOW // 2))
        # botón volver a jugar
        btn_text = font.render("Volver a jugar", True, (255, 255, 255))
        btn_rect = btn_text.get_rect(center=(ks.WIDTH_WINDOW // 2, ks.HIGH_WINDOW // 2 + 60))
        play_again_rect = btn_rect.inflate(20, 12)
        pygame.draw.rect(window, (50, 50, 50), play_again_rect)
        window.blit(btn_text, btn_rect)
    elif game_over:
        texto_derrota = font.render("¡GAME OVER! Has sido derrotado.", True, (255, 0, 0))
        window.blit(texto_derrota, (ks.WIDTH_WINDOW // 2 - 200, ks.HIGH_WINDOW // 2))
        btn_text = font.render("Volver a jugar", True, (255, 255, 255))
        btn_rect = btn_text.get_rect(center=(ks.WIDTH_WINDOW // 2, ks.HIGH_WINDOW // 2 + 60))
        play_again_rect = btn_rect.inflate(20, 12)
        pygame.draw.rect(window, (50, 50, 50), play_again_rect)
        window.blit(btn_text, btn_rect)
    #############

       
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

        if event.type == pygame.KEYDOWN:
            # Solo permitir cambiar el estado de movimiento si no está congelado
            if not frozen:
                if event.key == pygame.K_a:
                    mover_izquierda = True
                if event.key == pygame.K_d:
                    mover_derecha = True
                if event.key == pygame.K_w:
                    mover_arriba = True
                if event.key == pygame.K_s:
                    mover_abajo = True

        if event.type == pygame.KEYUP:
            if event.key == pygame.K_a:
                mover_izquierda = False
            if event.key == pygame.K_d:
                mover_derecha = False
            if event.key == pygame.K_w:
                mover_arriba = False
            if event.key == pygame.K_s:
                mover_abajo = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Si se muestra el botón de volver a jugar, comprobar click en él
            if play_again_rect and (victoria or game_over) and play_again_rect.collidepoint(event.pos):
                reset_game()
            else:
                # Solo disparar si no está congelado
                if not frozen:
                    bullet = Bullet(
                        Gun.forma.centerx,
                        Gun.forma.centery,
                        Gun.angle,
                        flip= Gun.giro_izquierda
                    )
                    sound_shoot.play()
                    balas.append(bullet)

    pygame.display.update()                   


pygame.quit()