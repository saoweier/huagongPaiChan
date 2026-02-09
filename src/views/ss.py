import time
import os
frames = [
    """
      O
     /|\\
     / \\
    """,
    """
      O
     /|\\
      / \\
    """,
    """
      O
     /|\\
     /\\
    """,
    """
      O
     /|\\
     / \\
    """,
]
while True:
    for frame in frames:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(frame)
        time.sleep(0.5)