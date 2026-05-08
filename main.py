from database import create_tables
import gui   # lance automatiquement l’interface Tkinter

def main():
    create_tables()   # crée les tables si elles n'existent pas

if __name__ == "__main__":
    create_tables()
    main()
