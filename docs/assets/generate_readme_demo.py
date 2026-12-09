from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "myredis-terminal-demo.gif"
WIDTH, HEIGHT = 1080, 520
BG = "#080d18"
PANEL = "#0d1524"
PANEL_EDGE = "#1c2a40"
MUTED = "#8292aa"
TEXT = "#e6edf7"
GREEN = "#5ee6a8"
BLUE = "#74c7ff"
ORANGE = "#ffbd6b"

FONT_PATH = Path("C:/Windows/Fonts/consola.ttf")
FONT_BOLD_PATH = Path("C:/Windows/Fonts/consolab.ttf")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD_PATH if bold else FONT_PATH
    return ImageFont.truetype(str(path), size)


def render(lines: list[tuple[str, str]], active: str = "", cursor: bool = False) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((28, 28, WIDTH - 28, HEIGHT - 28), radius=22,
                           fill=PANEL, outline=PANEL_EDGE, width=2)
    draw.rounded_rectangle((29, 29, WIDTH - 29, 92), radius=21, fill="#111c2e")
    draw.rectangle((29, 69, WIDTH - 29, 92), fill="#111c2e")
    for x, color in ((58, "#ff6b6b"), (82, "#ffca64"), (106, "#4fd6a0")):
        draw.ellipse((x, 51, x + 12, 63), fill=color)
    draw.text((142, 45), "MYREDIS  /  LIVE SESSION", font=font(18, True), fill=TEXT)
    draw.text((WIDTH - 286, 47), "127.0.0.1:6379   ● ONLINE", font=font(14), fill=GREEN)

    y = 108
    line_font = font(18)
    for kind, value in lines:
        if kind == "command":
            draw.text((58, y), "›", font=font(22, True), fill=BLUE)
            draw.text((84, y), value, font=line_font, fill=TEXT)
        elif kind == "response":
            draw.text((84, y), value, font=line_font, fill=GREEN)
        elif kind == "info":
            draw.text((58, y), value, font=line_font, fill=MUTED)
        y += 28
    if active:
        draw.text((58, y), "›", font=font(22, True), fill=BLUE)
        draw.text((84, y), active, font=line_font, fill=TEXT)
        if cursor:
            x = 84 + draw.textlength(active, font=line_font) + 2
            draw.rectangle((x, y + 4, x + 10, y + 23), fill=BLUE)
    return image


def main() -> None:
    frames: list[Image.Image] = []
    durations: list[int] = []

    def add(image: Image.Image, duration: int = 65) -> None:
        frames.append(image)
        durations.append(duration)

    history: list[tuple[str, str]] = [("info", "# Java 21  ·  RESP2  ·  Virtual threads  ·  AOF + snapshots")]
    add(render(history), 500)
    session = [
        ("PING", "+PONG"),
        ("SET cache:greeting \"Hello from MyRedis\"", "+OK"),
        ("GET cache:greeting", "$Hello from MyRedis"),
        ("INCR metrics:requests", ":1"),
        ("LPUSH queue:jobs build ship learn", ":3"),
        ("LRANGE queue:jobs 0 -1", "* ship  ·  learn  ·  build"),
    ]
    for command, response in session:
        typed = ""
        for char in command:
            typed += char
            add(render(history, typed, cursor=True), 24)
        add(render(history, typed), 180)
        history.extend([("command", typed), ("response", response)])
        add(render(history), 520)
    add(render(history), 1_100)
    frames[0].save(OUTPUT, save_all=True, append_images=frames[1:], duration=durations,
                   loop=0, optimize=True, disposal=2)
    print(f"Created {OUTPUT} ({OUTPUT.stat().st_size:,} bytes, {len(frames)} frames)")


if __name__ == "__main__":
    main()
