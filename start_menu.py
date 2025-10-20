import pygame as pg
import math, os, random
from typing import List, Optional, Tuple, Dict
from game_save import get_unlocked_avatars, is_level_unlocked

# --- Theme ---
COLOR_BG_DARK   = (10, 12, 18)
COLOR_TEXT_MAIN = (240, 248, 255)
COLOR_TEXT_SUB  = (190, 198, 210)
COLOR_CARD_BODY = (34, 38, 46)
COLOR_CARD_INNER= (52, 58, 66)
COLOR_BORDER    = (100, 112, 124)
COLOR_ACCENT    = (0, 255, 210)       # neon cyan-green
COLOR_ACCENT_2  = (255, 60, 200)      # magenta

BG_CANDIDATES = [
    "images/bg_start.png",
]

# UI/game speed for menu animations: values <1.0 slow animations
UI_GAME_SPEED = 0.7

# -------------------- UI Primitives --------------------

class LevelButton:
    """Custom level selection button with lock/unlock status"""
    def __init__(self, rect: pg.Rect, level_num: int, font: pg.font.Font, on_click):
        self.rect = pg.Rect(rect)
        self.level_num = level_num
        self.font = font
        self.on_click = on_click
        self.hover = False
        self.pressed = False
        self.unlocked = is_level_unlocked(level_num)

    def handle(self, event):
        if event.type == pg.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.pressed = True
        elif event.type == pg.MOUSEBUTTONUP and event.button == 1:
            if self.pressed and self.rect.collidepoint(event.pos):
                self.on_click(self.level_num)
            self.pressed = False

    def draw(self, surf: pg.Surface, t: float):
        # Refresh unlock status each draw
        self.unlocked = is_level_unlocked(self.level_num)
        
        # Colors based on unlock status
        if self.unlocked:
            bg_color = COLOR_ACCENT if self.hover else COLOR_CARD_BODY
            text_color = COLOR_BG_DARK if self.hover else COLOR_TEXT_MAIN
            border_color = COLOR_ACCENT_2 if self.hover else COLOR_BORDER
        else:
            bg_color = (50, 50, 50)
            text_color = (100, 100, 100)
            border_color = (80, 80, 80)
        
        # Draw button background
        pg.draw.rect(surf, bg_color, self.rect, border_radius=8)
        pg.draw.rect(surf, border_color, self.rect, 3, border_radius=8)
        
        # Draw level number and lock/unlock icon
        if self.unlocked:
            text = f"Level {self.level_num}"
            icon = "🔓" if self.level_num > 1 else "▶️"
        else:
            text = f"Level {self.level_num}"
            icon = "🔒"
        
        # Draw text
        text_surf = self.font.render(text, True, text_color)
        text_rect = text_surf.get_rect(center=(self.rect.centerx, self.rect.centery - 10))
        surf.blit(text_surf, text_rect)
        
        # Draw icon
        icon_surf = self.font.render(icon, True, text_color)
        icon_rect = icon_surf.get_rect(center=(self.rect.centerx, self.rect.centery + 15))
        surf.blit(icon_surf, icon_rect)

class Button:
    def __init__(self, rect: pg.Rect, text: str, font: pg.font.Font,
                 on_click, *, glow=False,
                 base_color=COLOR_TEXT_MAIN,
                 accent_color=COLOR_ACCENT):
        self.rect = pg.Rect(rect)
        self.text = text
        self.font = font
        self.on_click = on_click
        self.glow = glow
        self.base_color = base_color
        self.accent_color = accent_color
        self.hover = False
        self.pressed = False

    def handle(self, event):
        if event.type == pg.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.pressed = True
        elif event.type == pg.MOUSEBUTTONUP and event.button == 1:
            if self.pressed and self.rect.collidepoint(event.pos):
                self.on_click()
            self.pressed = False

    def draw(self, surf: pg.Surface, t: float):
        radius = 16
        bg = (26, 28, 36)
        fg = self.base_color
        border = self.accent_color if self.hover else COLOR_BORDER

        pg.draw.rect(surf, bg, self.rect, border_radius=radius)
        pg.draw.rect(surf, border, self.rect, width=2, border_radius=radius)

        # START glow disabled per user request (glow flag ignored here)
        txt_surf = self.font.render(self.text, True, fg)
        txt_rect = txt_surf.get_rect(center=self.rect.center)
        surf.blit(txt_surf, txt_rect)

def draw_card(surf: pg.Surface, rect: pg.Rect, title: str, selected: bool):
    radius = 14
    body = COLOR_CARD_BODY
    border = COLOR_ACCENT if selected else COLOR_BORDER
    inner = COLOR_CARD_INNER
    pg.draw.rect(surf, body, rect, border_radius=radius)
    pg.draw.rect(surf, border, rect, width=2, border_radius=radius)
    inner_rect = rect.inflate(-16, -22)
    pg.draw.rect(surf, inner, inner_rect, border_radius=radius-4)

    font = pg.font.SysFont("arial", max(16, rect.height//6), bold=True)
    label = font.render(title, True, COLOR_TEXT_MAIN)
    label_rect = label.get_rect(center=(rect.centerx, rect.bottom - 18))
    surf.blit(label, label_rect)

    thumb_rect = rect.inflate(-26, -60)
    pg.draw.rect(surf, (120, 220, 240), thumb_rect, border_radius=10)
    pg.draw.rect(surf, (18, 28, 34), thumb_rect, width=3, border_radius=10)

class Picker:
    def __init__(self, title: str, items: List[str], size: Tuple[int,int]):
        self.title = title
        self.items = items
        self.idx = 0
        self.size = size
        self.font_title = pg.font.SysFont("arial", 40, bold=True)
        self.font_hint = pg.font.SysFont("arial", 20)

    @property
    def value(self):
        if not self.items: return ""
        return self.items[self.idx % len(self.items)]

    def next(self): 
        if self.items: self.idx = (self.idx + 1) % len(self.items)

    def prev(self):
        if self.items: self.idx = (self.idx - 1) % len(self.items)

    def draw(self, surf: pg.Surface):
        W, H = self.size
        overlay = pg.Surface((W, H), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        surf.blit(overlay, (0, 0))

        card_w, card_h = int(W*0.62), int(H*0.6)
        card = pg.Rect((W-card_w)//2, (H-card_h)//2, card_w, card_h)
        draw_card(surf, card, self.value, selected=True)

        title_s = self.font_title.render(self.title, True, COLOR_TEXT_MAIN)
        title_r = title_s.get_rect(midtop=(W//2, card.top-48))
        surf.blit(title_s, title_r)

        hint = "← / → switch    •    ENTER confirm    •    ESC close"
        hint_s = self.font_hint.render(hint, True, COLOR_TEXT_SUB)
        hint_r = hint_s.get_rect(midtop=(W//2, card.bottom+12))
        surf.blit(hint_s, hint_r)

        ax = card.left - 36; ay = card.centery
        bx = card.right + 36; by = card.centery
        pg.draw.polygon(surf, COLOR_TEXT_MAIN, [(ax+16, ay), (ax, ay-14), (ax, ay+14)])
        pg.draw.polygon(surf, COLOR_TEXT_MAIN, [(bx-16, by), (bx, by-14), (bx, by+14)])

# ------------- Background helpers -------------
def try_load_bg(size: Tuple[int,int]) -> Optional[pg.Surface]:
    W, H = size
    for path in BG_CANDIDATES:
        if os.path.isfile(path):
            img = pg.image.load(path).convert()
            # scale to fill while keeping aspect
            iw, ih = img.get_size()
            scale = max(W/iw, H/ih)
            new_size = (int(iw*scale), int(ih*scale))
            img = pg.transform.smoothscale(img, new_size)
            # center-crop to exact size
            x = (new_size[0] - W)//2
            y = (new_size[1] - H)//2
            img = img.subsurface(pg.Rect(x, y, W, H)).copy()
            return img
    return None

def make_bokeh(W, H, count=30):
    rng = random.Random(42)
    dots = []
    for _ in range(count):
        r = rng.randint(6, 22)
        x = rng.randint(-r, W+r)
        y = rng.randint(-r, H+r)
        # scale initial dot drift speed by UI_GAME_SPEED to slow background
        speed = rng.uniform(8, 18) * UI_GAME_SPEED
        alpha = rng.randint(40, 100)
        dots.append([x, y, r, speed, alpha])
    return dots

def draw_vibrant_bg(surf: pg.Surface, t: float, dots):
    W, H = surf.get_size()
    # vertical gradient (purple -> deep blue)
    grad = pg.Surface((W, H), pg.SRCALPHA)
    for i in range(H):
        a = max(0, 255 - int(i * 255 / H))
        col = (50, 0, 100, int(a*0.22))
        pg.draw.line(grad, col, (0, i), (W, i))
    surf.blit(grad, (0, 0))
    # radial moving light
    cx = int(W*0.65 + 40*math.sin(t*0.6))
    cy = int(H*0.35 + 30*math.cos(t*0.9))
    rad = int(min(W, H)*0.55)
    light = pg.Surface((W, H), pg.SRCALPHA)
    for r in range(rad, 0, -6):
        a = max(0, int(140 * (r/rad)**2))
        pg.draw.circle(light, (0, 220, 200, a), (cx, cy), r)
    surf.blit(light, (0, 0), special_flags=pg.BLEND_ADD)
    # drifting bokeh dots
    for d in dots:
        d[0] += d[3]*0.016  # x
        if d[0] - d[2] > W: d[0] = -d[2]
        pg.draw.circle(surf, (255, 255, 255, d[4]), (int(d[0]), int(d[1])), d[2])

def run_start_menu(screen: pg.Surface,
                   stages: Optional[List[str]] = None) -> Dict[str, object]:
    pg.display.set_caption("Jump Rush — Start Menu")
    clock = pg.time.Clock()
    W, H = screen.get_size()

    if stages is None: stages = ["Training", "Forest"]  # Keep for compatibility
    
    selected_stage = stages[0]
    selected_level = 1  # Default to level 1
    open_picker: Optional[Picker] = None

    title_font = pg.font.SysFont("arial", 66, bold=True)
    btn_font = pg.font.SysFont("arial", 28, bold=True)
    small_font = pg.font.SysFont("arial", 18)

    # helper to draw a richer avatar picker UI (large card, big thumbnail, filename)
    def draw_avatar_picker(p: Picker):
        # Dark overlay background
        overlay = pg.Surface((W, H), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        screen.blit(overlay, (0, 0))
        
        # card size and placement — optimized positioning
        card_w, card_h = int(W*0.58), int(H*0.48)
        card_top = int(H * 0.3)
        card = pg.Rect((W-card_w)//2, card_top, card_w, card_h)
        
        # Draw main card
        pg.draw.rect(screen, COLOR_CARD_BODY, card, border_radius=16)
        pg.draw.rect(screen, COLOR_ACCENT, card, width=3, border_radius=16)
        inner_rect = card.inflate(-20, -20)
        pg.draw.rect(screen, COLOR_CARD_INNER, inner_rect, border_radius=12)

        # Title at top of screen
        title_font = pg.font.SysFont("arial", 36, bold=True)
        title_text = title_font.render(p.title, True, COLOR_TEXT_MAIN)
        title_rect = title_text.get_rect(midtop=(W//2, card.top - 60))
        screen.blit(title_text, title_rect)

        # arrows with better positioning
        ax = card.left - 70; ay = card.centery
        bx = card.right + 70; by = card.centery
        arrow_size = 22
        # Left arrow
        pg.draw.polygon(screen, COLOR_ACCENT, [(ax+arrow_size, ay), (ax, ay-arrow_size), (ax, ay+arrow_size)])
        # Right arrow  
        pg.draw.polygon(screen, COLOR_ACCENT, [(bx-arrow_size, by), (bx, by-arrow_size), (bx, by+arrow_size)])

        # Large thumbnail preview centered in card
        sel = p.value
        avatar_dir = os.path.join("images", "avatar")
        candidate = os.path.join(avatar_dir, sel)
        if not os.path.isfile(candidate):
            candidate = os.path.join("images", sel)
        if os.path.isfile(candidate):
            try:
                thumb = pg.image.load(candidate).convert_alpha()
                thumb_size = int(min(card_w, card_h) * 0.5)
                thumb = pg.transform.smoothscale(thumb, (thumb_size, thumb_size))
                thumb_rect = thumb.get_rect(center=(card.centerx, card.centery - 20))
                
                # Subtle glow effect around thumbnail
                glow = pg.Surface((thumb_size + 30, thumb_size + 30), pg.SRCALPHA)
                pg.draw.rect(glow, (*COLOR_ACCENT, 60), glow.get_rect(), border_radius=thumb_size//2 + 15)
                glow_rect = glow.get_rect(center=thumb_rect.center)
                screen.blit(glow, glow_rect)
                
                # Dark shadow
                shadow = pg.Surface((thumb_size + 8, thumb_size + 8), pg.SRCALPHA)
                shadow.fill((0, 0, 0, 120))
                shadow_rect = shadow.get_rect(center=(thumb_rect.centerx + 3, thumb_rect.centery + 3))
                screen.blit(shadow, shadow_rect)
                
                screen.blit(thumb, thumb_rect)
            except Exception:
                pass

        # Filename below thumbnail with better styling
        base, ext = os.path.splitext(sel)
        display_name = base
        if len(display_name) > 24:
            display_name = display_name[:21] + "..."
            
        fname_font = pg.font.SysFont("arial", 24, bold=True)
        fname_text = fname_font.render(display_name, True, COLOR_TEXT_MAIN)
        fname_rect = fname_text.get_rect(midtop=(card.centerx, card.bottom - 50))
        
        # Stylized pill background
        pad_x, pad_y = 16, 8
        pill_rect = pg.Rect(fname_rect.left - pad_x, fname_rect.top - pad_y, 
                           fname_rect.width + pad_x*2, fname_rect.height + pad_y*2)
        pg.draw.rect(screen, (0, 0, 0, 220), pill_rect, border_radius=pill_rect.height//2)
        pg.draw.rect(screen, COLOR_ACCENT_2, pill_rect, width=2, border_radius=pill_rect.height//2)
        screen.blit(fname_text, fname_rect)
        
        # Instructions at bottom
        hint_font = pg.font.SysFont("arial", 18)
        hint_text = "← / → switch    •    ENTER confirm    •    ESC close"
        hint_surface = hint_font.render(hint_text, True, COLOR_TEXT_SUB)
        hint_rect = hint_surface.get_rect(midtop=(W//2, card.bottom + 20))
        screen.blit(hint_surface, hint_rect)

    result = {"start": False, "stage": selected_stage, "level": selected_level, "quit": False}

    # Avatar path will be filled when a character is selected (or left None)
    result["avatar_path"] = None

    def on_start():
        result["start"] = True

    def on_select_level(level_num):
        nonlocal selected_level
        # Always update the selected level from the UI control. Visual lock state
        # is still displayed but selection is permitted so the user can preview
        # or attempt to start any level (game will still enforce progression on load).
        selected_level = level_num
        result["level"] = level_num
        # Just update selected level, don't auto-start
        # User needs to press START button to begin game



    def on_pick_avatar():
        nonlocal open_picker
        # Get only unlocked avatars from save system
        unlocked_avatars = get_unlocked_avatars()
        
        # Ensure we have the full path for each avatar
        avatar_files = []
        avatar_dir = os.path.join("images", "avatar")
        
        for avatar_name in unlocked_avatars:
            # Check if avatar exists in avatar directory
            avatar_path = os.path.join(avatar_dir, avatar_name)
            if os.path.exists(avatar_path):
                avatar_files.append(avatar_name)
            # Fallback to top-level images directory
            elif os.path.exists(os.path.join("images", avatar_name)):
                avatar_files.append(avatar_name)
        
        # Ensure we always have at least one avatar
        if not avatar_files:
            avatar_files = ["avatar.png"]
            
        open_picker = Picker("Select Avatar", avatar_files, (W, H))
        # default to first
        open_picker.idx = 0

    def on_quit():
        result["quit"] = True

    btn_w, btn_h = int(W*0.36), 66
    col_x = (W - btn_w)//2
    y0 = int(H*0.34)  # slightly higher stack
    gap = 18

    buttons = [
        Button(pg.Rect(col_x, y0 + (btn_h+gap)*0, btn_w, btn_h), "START", btn_font, on_start, glow=False),
        Button(pg.Rect(col_x, y0 + (btn_h+gap)*1, btn_w, btn_h), "Select Avatar", btn_font, on_pick_avatar),
        Button(pg.Rect(col_x, y0 + (btn_h+gap)*2, btn_w, btn_h), "Quit", btn_font, on_quit),
    ]
    
    # Level selection buttons
    level_btn_w, level_btn_h = 80, 80
    levels_per_row = 5
    level_gap = 15
    total_width = levels_per_row * level_btn_w + (levels_per_row - 1) * level_gap
    start_x = (W - total_width) // 2
    level_y = y0 + (btn_h+gap)*3 + 30  # Position below main buttons

    level_buttons = []
    for i in range(5):  # 5 levels
        level_num = i + 1
        x = start_x + i * (level_btn_w + level_gap)
        level_buttons.append(
            LevelButton(pg.Rect(x, level_y, level_btn_w, level_btn_h), 
                       level_num, btn_font, on_select_level)
        )

    t = 0.0
    # Background prep
    bg_img = try_load_bg((W, H))
    dots = make_bokeh(W, H, count=40) if bg_img is None else []

    while True:
        dt = clock.tick(60) / 1000.0
        # scale time progression for menu animations so they run slower
        t += dt * UI_GAME_SPEED

        for event in pg.event.get():
            if event.type == pg.QUIT:
                result["quit"] = True
                return result

            if open_picker:
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_ESCAPE:
                        open_picker = None
                    if event.key in (pg.K_RETURN, pg.K_KP_ENTER):
                        title = open_picker.title
                        val = open_picker.value
                        if title.startswith("Select Avatar"):
                            # the picker returns filename; resolve to full path
                            # prefer images/avatar/ first
                            avatar_dir = os.path.join("images", "avatar")
                            candidate = os.path.join(avatar_dir, val)
                            if not os.path.isfile(candidate):
                                # fallback to top-level images
                                candidate = os.path.join("images", val)
                            result["avatar_path"] = candidate
                            
                            # Also save selected avatar to save file
                            import game_save
                            save_data = game_save.load_game_data()
                            save_data["selected_avatar"] = val
                            game_save.save_game_data(save_data)

                        open_picker = None
                    elif event.key in (pg.K_LEFT, pg.K_a):
                        open_picker.prev()
                    elif event.key in (pg.K_RIGHT, pg.K_d):
                        open_picker.next()
                continue

            for b in buttons:
                b.handle(event)
            
            for lb in level_buttons:
                lb.handle(event)

            if event.type == pg.KEYDOWN:
                if event.key in (pg.K_RETURN, pg.K_SPACE):
                    on_start()

        if result["quit"] or result["start"]:
            return result

        # ----- Draw prominent background -----
        if bg_img:
            screen.blit(bg_img, (0, 0))
            # add subtle color wash
            wash = pg.Surface((W, H), pg.SRCALPHA)
            wash.fill((20, 0, 40, 40))
            screen.blit(wash, (0, 0), special_flags=pg.BLEND_ADD)
        else:
            screen.fill(COLOR_BG_DARK)
            draw_vibrant_bg(screen, t, dots)

        # Title (higher)
        title = "JUMP RUSH"
        title_s = title_font.render(title, True, COLOR_TEXT_MAIN)
        title_r = title_s.get_rect(center=(W//2, int(H*0.16)))
        underline = pg.Rect(0, 0, title_r.width + 40, 6)
        underline.center = (W//2, title_r.bottom + 12)
        pg.draw.rect(screen, COLOR_ACCENT, underline, border_radius=3)
        pg.draw.rect(screen, COLOR_ACCENT_2, underline.inflate(18, 0), width=2, border_radius=4)
        screen.blit(title_s, title_r)

        # Draw avatar preview (small) if available. If user selected an avatar, preview that.
        preview_path = result.get("avatar_path")
        if not preview_path:
            # Get selected avatar from save file
            import game_save
            selected_avatar = game_save.get_selected_avatar()
            # Try images/avatar/ first, then images/
            avatar_dir = os.path.join("images", "avatar")
            candidate = os.path.join(avatar_dir, selected_avatar)
            if os.path.exists(candidate):
                preview_path = candidate
            else:
                preview_path = os.path.join("images", selected_avatar)
        
        # Fallback to default
        if not preview_path or not os.path.exists(preview_path):
            preview_path = os.path.join("images", "avatar.png")
        if preview_path and os.path.isfile(preview_path):
            try:
                avatar_img = pg.image.load(preview_path).convert_alpha()
                avatar_img = pg.transform.smoothscale(avatar_img, (64, 64))
                avatar_rect = avatar_img.get_rect(midleft=(title_r.right + 12, title_r.centery))
                screen.blit(avatar_img, avatar_rect)
            except Exception:
                # ignore preview errors
                pass

        # Buttons
        for b in buttons:
            b.draw(screen, t)
            
        # Level selection title
        level_title = btn_font.render("Select Level:", True, COLOR_TEXT_MAIN)
        title_rect = level_title.get_rect(center=(W//2, level_y - 35))
        screen.blit(level_title, title_rect)
        
        # Level buttons
        for lb in level_buttons:
            lb.draw(screen, t)
            
        # Current selection indicator
        if selected_level:
            sel_text = small_font.render(f"Selected: Level {selected_level}", True, COLOR_ACCENT)
            sel_rect = sel_text.get_rect(center=(W//2, level_y + level_btn_h + 25))
            screen.blit(sel_text, sel_rect)

        # Footer
        foot = small_font.render("ENTER/SPACE: Start • ESC: Close picker • v1.0", True, COLOR_TEXT_SUB)
        screen.blit(foot, foot.get_rect(midbottom=(W//2, H-14)))

        if open_picker:
            # use the richer avatar picker for avatar selection
            if open_picker.title.startswith("Select Avatar"):
                draw_avatar_picker(open_picker)
            else:
                open_picker.draw(screen)

        pg.display.flip()

