# Michal Wlazlo s160760 Programowanie wysokopoziomowe Zadanie 3


# klasa reprezentujaca ksiazke
class Book:

    def __init__(self, tytul, autor, sztuki):
        self.tytul = tytul
        self.autor = autor
        self._sztuki = sztuki  # podkreslnik bo nie chcemy zeby ktos zmienial to z zewnatrz
        self._calkowita_liczba_sztuk = sztuki  # zachowujemy pierwotna ilosc do statystyk
        self.rezerwacje = []  # kto zarezerwowal (loginy czytelnikow)

    # zmniejsza liczbe dostepnych egzemplarzy o 1
    def wypozycz(self):
        if self._sztuki > 0:
            self._sztuki -= 1
            return True
        return False

    # oddanie ksiazki - dodajemy egzemplarz z powrotem
    def zwroc(self):
        self._sztuki += 1

    # getter do sprawdzenia ile jest na stanie
    def ile_dostepnych(self):
        return self._sztuki

    # getter do statystyk popytu
    def ile_wszystkich(self):
        return self._calkowita_liczba_sztuk

    # zeby print() ladnie wyswietlal ksiazke
    def __str__(self):
        rezer = " (ZAREZERWOWANA)" if self.rezerwacje else ""
        return f'"{self.tytul}" - {self.autor} (dostepne: {self._sztuki}){rezer}'


# bazowa klasa uzytkownika - Reader i Librarian beda po niej dziedziczyc
class User:

    def __init__(self, login, haslo, rola):
        self.login = login
        self._haslo = haslo  # z podkreslnikiem zeby nie bylo widoczne na zewnatrz
        self.rola = rola

    # porownuje haslo
    def sprawdz_haslo(self, haslo):
        return self._haslo == haslo

    def __str__(self):
        return f"{self.rola}: {self.login}"


# czytelnik - dziedziczy z User
class Reader(User):

    def __init__(self, login, haslo):
        super().__init__(login, haslo, "czytelnik")
        self.wypozyczone = []  # lista wypozyczonych ksiazek
        self.prosby = []  # lista prosb o przedluzenie

    # polimorfizm - kazda rola ma swoje menu
    def menu(self):
        print(f"\nMENU CZYTELNIKA ({self.login})")
        print("1. Przegladaj katalog (Wszystkie)")
        print("2. Wyszukaj i filtruj katalog")
        print("3. Sortuj katalog")
        print("4. Wypozycz / Zarezerwuj ksiazke")
        print("5. Zwroc ksiazke")
        print("6. Moje wypozyczenia")
        print("7. Prosba o przedluzenie")
        print("0. Wyloguj")


# bibliotekarz - tez dziedziczy z User
class Librarian(User):

    def __init__(self, login, haslo):
        super().__init__(login, haslo, "bibliotekarz")

    # inne menu niz czytelnik
    def menu(self):
        print(f"\nMENU BIBLIOTEKARZA ({self.login})")
        print("1. Przegladaj katalog (Wszystkie)")
        print("2. Wyszukaj i filtruj katalog")
        print("3. Sortuj katalog")
        print("4. Lista wypozyczen")
        print("5. Obsluga prosb o przedluzenie")
        print("6. Statystyki biblioteki")
        print("0. Wyloguj")


# glowna klasa - laczy ksiazki i uzytkownikow
class Library:

    def __init__(self):
        self._ksiazki = []
        self._uzytkownicy = []

    def dodaj_ksiazke(self, ksiazka):
        self._ksiazki.append(ksiazka)

    def dodaj_uzytkownika(self, uzytkownik):
        self._uzytkownicy.append(uzytkownik)

    def pobierz_ksiazki(self):
        return self._ksiazki

    def pobierz_uzytkownikow(self):
        return self._uzytkownicy

    # funkcja wyzszego rzedu - przyjmuje predykat
    def filtruj_katalog(self, predykat):
        # zamiana filter na liste
        return list(filter(predykat, self._ksiazki))

    # klucz_sortowania to funkcja uzywana do sortowania
    def sortuj_katalog(self, klucz_sortowania, odwrotnie=False):
        return sorted(self._ksiazki, key=klucz_sortowania, reverse=odwrotnie)

    # szuka uzytkownika po loginie i sprawdza haslo
    def zaloguj(self, login, haslo):
        for u in self._uzytkownicy:
            if u.login == login and u.sprawdz_haslo(haslo):
                return u
        return None

    # wypozyczanie / rezerwacja ksiazki
    def wypozycz_lub_rezerwuj(self, czytelnik, ksiazka):
        if ksiazka in czytelnik.wypozyczone:
            print("Masz juz ta ksiazke.")
            return

        if ksiazka.wypozycz():
            czytelnik.wypozyczone.append(ksiazka)
            print(f'Wypozyczono: "{ksiazka.tytul}"')
        else:
            # Rezerwacja gdy brak dostepnych sztuk
            print(f'Brak egzemplarzy: "{ksiazka.tytul}"')
            chce_zarezerwowac = input("Czy chcesz zarezerwowac ta ksiazke? (t/n): ").strip().lower()
            if chce_zarezerwowac == 't':
                if czytelnik.login not in ksiazka.rezerwacje:
                    ksiazka.rezerwacje.append(czytelnik.login)
                    print("Pomyslnie zarezerwowano!")
                else:
                    print("Juz wczesniej zarezerwowales ten tytul.")

    # zwracanie ksiazki
    def zwroc(self, czytelnik, ksiazka):
        if ksiazka not in czytelnik.wypozyczone:
            print("Nie masz tej ksiazki.")
            return
        ksiazka.zwroc()
        czytelnik.wypozyczone.remove(ksiazka)
        # jesli byla prosba o przedluzenie to ja kasujemy
        if ksiazka in czytelnik.prosby:
            czytelnik.prosby.remove(ksiazka)
        print(f'Zwrocono: "{ksiazka.tytul}"')

    # wysylanie prosby o przedluzenie
    def wysylaj_prosbe(self, czytelnik, ksiazka):
        if ksiazka not in czytelnik.wypozyczone:
            print("Nie masz tej ksiazki.")
            return
        if ksiazka in czytelnik.prosby:
            print("Prosba juz wyslana.")
            return
        czytelnik.prosby.append(ksiazka)
        print(f'Wyslano prosbe o przedluzenie: "{ksiazka.tytul}"')

    # lista wszystkich wypozyczen - dla bibliotekarza
    def wszystkie_wypozyczenia(self):
        wynik = []
        for u in self._uzytkownicy:
            if isinstance(u, Reader):
                for k in u.wypozyczone:
                    wynik.append((u, k))
        return wynik

    # lista prosb o przedluzenie - tez dla bibliotekarza
    def wszystkie_prosby(self):
        wynik = []
        for u in self._uzytkownicy:
            if isinstance(u, Reader):
                for k in u.prosby:
                    wynik.append((u, k))
        return wynik

    # akceptacja prosby
    def akceptuj_prosbe(self, czytelnik, ksiazka):
        czytelnik.prosby.remove(ksiazka)
        print(f'Zaakceptowano przedluzenie: "{ksiazka.tytul}" dla {czytelnik.login}')

    # odrzucenie prosby
    def odrzuc_prosbe(self, czytelnik, ksiazka):
        czytelnik.prosby.remove(ksiazka)
        print(f'Odrzucono przedluzenie: "{ksiazka.tytul}" dla {czytelnik.login}')


# dane poczatkowe - te same co w zadaniu 1 i 2
def stworz_dane():
    lib = Library()

    # ksiazki
    lib.dodaj_ksiazke(Book("Wiedzmin", "Andrzej Sapkowski", 3))
    lib.dodaj_ksiazke(Book("Pan Tadeusz", "Adam Mickiewicz", 2))
    lib.dodaj_ksiazke(Book("Hobbit", "J.R.R. Tolkien", 10))
    lib.dodaj_ksiazke(Book("Lsnienie", "Stephen King", 4))
    lib.dodaj_ksiazke(Book("Dzieci z Bullerbyn", "Astrid Lindgren", 0))  # zero zeby moc od razu przetestowac rezerwacje!

    # uzytkownicy + konto bibliotekarza
    lib.dodaj_uzytkownika(Reader("Michal", "tajne123"))
    lib.dodaj_uzytkownika(Reader("Maciej", "tajne456"))
    lib.dodaj_uzytkownika(Reader("Magda", "tajne789"))
    lib.dodaj_uzytkownika(Librarian("admin", "admin"))

    return lib


# wypisuje ksiazki z numeracją
def pokaz_ksiazki(lista):
    if not lista:
        print("Brak ksiazek spelniajacych kryteria.")
        return
    for i, k in enumerate(lista, 1):
        print(f"  {i}. {k}")


# wybor ksiazki po numerze z listy
def wybierz_ksiazke(lista):
    pokaz_ksiazki(lista)
    try:
        nr = int(input("Podaj numer (0 to anuluj): "))
        if 1 <= nr <= len(lista):
            return lista[nr - 1]
    except ValueError:
        print("Podaj liczbe.")
    return None


# pomocnicza - wyszukiwanie uzywane w obu menu
def menu_wyszukiwania(lib):
    print("\nOPCJE WYSZUKIWANIA:")
    print("1. Szukaj po frazie (tytul lub autor)")
    print("2. Pokaz tylko dostepne ksiazki (sztuki > 0)")
    
    w = input("Wybierz: ").strip()
    if w == "1":
        fraza = input("Podaj fraze: ").strip().lower()
        # filtrowanie wedlug zawartosci tytulu lub autora
        znalezione = lib.filtruj_katalog(lambda b: fraza in b.tytul.lower() or fraza in b.autor.lower())
        print("\nWYNIKI WYSZUKIWANIA:")
        pokaz_ksiazki(znalezione)
    elif w == "2":
        # filtrowanie dostepnych ksiazek
        dostepne = [b for b in lib.pobierz_ksiazki() if b.ile_dostepnych() > 0]
        print("\nDOSTEPNE KSIAZKI:")
        pokaz_ksiazki(dostepne)
    else:
        print("Bledny wybor.")


# pomocnicza - sortowanie uzywane w obu menu
def menu_sortowania(lib):
    print("\nOPCJE SORTOWANIA:")
    print("1. Wedlug tytulu (alfabetycznie)")
    print("2. Wedlug autora (alfabetycznie)")
    print("3. Wedlug dostepnych sztuk (malejaco)")

    w = input("Wybierz: ").strip()
    if w == "1":
        posortowane = lib.sortuj_katalog(lambda b: b.tytul)
        pokaz_ksiazki(posortowane)
    elif w == "2":
        posortowane = lib.sortuj_katalog(lambda b: b.autor)
        pokaz_ksiazki(posortowane)
    elif w == "3":
        # reverse=True bo ma byc malejaco
        posortowane = lib.sortuj_katalog(lambda b: b.ile_dostepnych(), odwrotnie=True)
        pokaz_ksiazki(posortowane)
    else:
        print("Bledny wybor.")


# petla menu czytelnika
def obsluz_czytelnika(lib, reader):
    while True:
        reader.menu()
        wybor = input("Wybierz: ").strip()

        if wybor == "1":
            print("\nKATALOG (Wszystkie)")
            pokaz_ksiazki(lib.pobierz_ksiazki())

        elif wybor == "2":
            menu_wyszukiwania(lib)

        elif wybor == "3":
            menu_sortowania(lib)

        elif wybor == "4":
            print("\nWYPOZYCZ / ZAREZERWUJ")
            ksiazka = wybierz_ksiazke(lib.pobierz_ksiazki())
            if ksiazka:
                lib.wypozycz_lub_rezerwuj(reader, ksiazka)

        elif wybor == "5":
            if not reader.wypozyczone:
                print("Nie masz wypozyczonych ksiazek.")
                continue
            print("\nTWOJE KSIAZKI")
            ksiazka = wybierz_ksiazke(list(reader.wypozyczone))
            if ksiazka:
                lib.zwroc(reader, ksiazka)

        elif wybor == "6":
            if not reader.wypozyczone:
                print("Nie masz wypozyczonych ksiazek.")
            else:
                print("\nMOJE WYPOZYCZENIA")
                for i, k in enumerate(reader.wypozyczone, 1):
                    info = " [prosba wyslana]" if k in reader.prosby else ""
                    print(f"  {i}. {k.tytul} - {k.autor}{info}")

        elif wybor == "7":
            if not reader.wypozyczone:
                print("Nie masz wypozyczonych ksiazek.")
                continue
            do_prosb = [k for k in reader.wypozyczone if k not in reader.prosby]
            if not do_prosb:
                print("Juz wyslales prosby dla wszystkich ksiazek.")
                continue
            print("\nWYBIERZ KSIAZKE")
            ksiazka = wybierz_ksiazke(do_prosb)
            if ksiazka:
                lib.wysylaj_prosbe(reader, ksiazka)

        elif wybor == "0":
            print("Wylogowano.")
            break

        else:
            print("Zly wybor, sprobuj ponownie.")


# petla menu bibliotekarza
def obsluz_bibliotekarza(lib, librarian):
    while True:
        librarian.menu()
        wybor = input("Wybierz: ").strip()

        if wybor == "1":
            print("\nKATALOG (Wszystkie)")
            pokaz_ksiazki(lib.pobierz_ksiazki())

        elif wybor == "2":
            menu_wyszukiwania(lib)

        elif wybor == "3":
            menu_sortowania(lib)

        elif wybor == "4":
            # kto co wypozyczyl
            wypozyczenia = lib.wszystkie_wypozyczenia()
            if not wypozyczenia:
                print("Nikt nic nie wypozyczyl.")
            else:
                print("\nWYPOZYCZENIA")
                for i, (czytelnik, ksiazka) in enumerate(wypozyczenia, 1):
                    print(f"  {i}. {ksiazka.tytul} - {ksiazka.autor} -> {czytelnik.login}")

        elif wybor == "5":
            # prosby o przedluzenie
            prosby = lib.wszystkie_prosby()
            if not prosby:
                print("Brak prosb o przedluzenie.")
            else:
                print("\nPROSBY O PRZEDLUZENIE")
                for i, (czytelnik, ksiazka) in enumerate(prosby, 1):
                    # sprawdzenie czy ksiazka jest zarezerwowana
                    rezerwacje_info = " [UWAGA: ZAREZERWOWANA!]" if ksiazka.rezerwacje else ""
                    print(f"  {i}. {ksiazka.tytul} ({ksiazka.autor}){rezerwacje_info} -> {czytelnik.login}")

                try:
                    nr = int(input("Numer prosby (0 to anuluj): "))
                    if nr == 0:
                        continue
                    if 1 <= nr <= len(prosby):
                        czytelnik, ksiazka = prosby[nr - 1]
                        odp = input("Zaakceptowac? (t/n): ").strip().lower()
                        if odp == "t":
                            lib.akceptuj_prosbe(czytelnik, ksiazka)
                        elif odp == "n":
                            lib.odrzuc_prosbe(czytelnik, ksiazka)
                        else:
                            print("Nieznana odpowiedz.")
                    else:
                        print("Zly numer.")
                except ValueError:
                    print("Podaj liczbe.")

        elif wybor == "6":
            print("\nSTATYSTYKI BIBLIOTEKI:")
            
            # najpopularniejsza ksiazka uzywajac max() na bazie roznicy (calkowita - dostepne)
            najpopularniejsza = max(lib.pobierz_ksiazki(), key=lambda b: b.ile_wszystkich() - b.ile_dostepnych())
            naj_wypozyczono = najpopularniejsza.ile_wszystkich() - najpopularniejsza.ile_dostepnych()
            print(f"- Najpopularniejsza ksiazka: '{najpopularniejsza.tytul}' (aktualnie wypozyczono: {naj_wypozyczono})")
            
            # suma wszystkich aktywnych wypozyczen
            czytelnicy = [u for u in lib.pobierz_uzytkownikow() if isinstance(u, Reader)]
            suma_wypozyczen = sum(len(c.wypozyczone) for c in czytelnicy)
            print(f"- Aktywne wypozyczenia ogolem: {suma_wypozyczen}")
            
            # lista czytelnikow posortowana malejaco po liczbie wypozyczonych ksiazek
            posortowani_czytelnicy = sorted(czytelnicy, key=lambda c: len(c.wypozyczone), reverse=True)
            print("- Ranking czytelnikow:")
            for i, c in enumerate(posortowani_czytelnicy, 1):
                print(f"  {i}. {c.login} ({len(c.wypozyczone)} wypozyczonych ksiazek)")

        elif wybor == "0":
            print("Wylogowano.")
            break

        else:
            print("Zly wybor, sprobuj ponownie.")


# start programu
def main():
    lib = stworz_dane()

    print("BIBLIOTEKA V2 (Funkcyjna)")

    while True:
        print("\nLOGOWANIE")
        login = input("Login (q to wyjscie): ").strip()
        if login == "q":
            print("Do widzenia!")
            break

        haslo = input("Haslo: ").strip()
        uzytkownik = lib.zaloguj(login, haslo)

        if uzytkownik is None:
            print("Bledny login lub haslo!")
            continue

        # wypisuje kto sie zalogowal (uzywa __str__)
        print(f"\nZalogowano jako: {uzytkownik}")

        # inne menu w zaleznosci od roli
        if isinstance(uzytkownik, Reader):
            obsluz_czytelnika(lib, uzytkownik)
        elif isinstance(uzytkownik, Librarian):
            obsluz_bibliotekarza(lib, uzytkownik)


if __name__ == "__main__":
    main()
