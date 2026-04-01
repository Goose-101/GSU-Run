import traceback
import pygame
import main

def monkey_patch():
    _get = pygame.event.get
    called = False
    frames = 0
    def mocked_get():
        nonlocal called, frames
        events = _get()
        frames += 1
        if frames == 2 and not called:
            events.append(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(400, 300))) # Click center start
            called = True
        if frames > 10:
            events.append(pygame.event.Event(pygame.QUIT)) # quit after a few frames
        return events
    pygame.event.get = mocked_get
    
    try:
        main.main()
    except Exception as e:
        with open("crash.txt", "w") as f:
            traceback.print_exc(file=f)

if __name__ == "__main__":
    monkey_patch()
