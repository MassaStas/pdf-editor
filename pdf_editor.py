# -*- coding: utf-8 -*-
"""
PDF-редактор без водяных знаков (консольная утилита, файл pdf_editor.py)
Зависимости: pip install pymupdf
Команды:
  merge     - объединить несколько PDF в один        merge a.pdf b.pdf -o out.pdf
  split     - разбить PDF на отдельные страницы     split file.pdf -o pages
  extract   - извлечь страницы (напр. 1,3,5-8)      extract file.pdf -p 1-3 -o out.pdf
  delete    - удалить страницы                      delete file.pdf -p 2 -o out.pdf
  rotate    - повернуть страницы (90/180/270)       rotate file.pdf -d 90 -o out.pdf
  text      - добавить текст на страницу            text file.pdf -t "Привет" --page 1 --x 72 --y 140 --size 14 -o out.pdf
  image     - вставить картинку                     image file.pdf -i logo.png --page 1 --x 72 --y 72 --w 200 -o out.pdf
  encrypt   - установить пароль                     encrypt file.pdf --password "pass" -o out.pdf
  decrypt   - снять пароль                          decrypt file.pdf --password "pass" -o out.pdf
  info      - информация о документе                info file.pdf
"""
import argparse, sys, os
try:
    import pymupdf as fitz
except ImportError:
    sys.exit("Нужен модуль PyMuPDF: pip install pymupdf")


def pages(spec, count):
    if not spec:
        return list(range(count))
    out = set()
    for part in spec.split(','):
        part = part.strip()
        try:
            if '-' in part:
                a, b = part.split('-')
                lo, hi = int(a), int(b)
                if lo > hi:
                    sys.exit(f"Диапазон «{part}»: начало больше конца")
                out.update(range(lo-1, hi))
            else:
                out.add(int(part)-1)
        except ValueError:
            sys.exit(f"Не понял номер страницы: «{part}»")
    bad = sorted(p+1 for p in out if p < 0 or p >= count)
    if bad:
        sys.exit(f"Нет таких страниц: {bad}")
    return sorted(out)


def open_pdf(path):
    try:
        return fitz.open(path)
    except Exception as e:
        sys.exit(f"Не удалось открыть «{path}»: {e}")


def check_out(src, out):
    if os.path.abspath(src) == os.path.abspath(out):
        sys.exit("Выходной файл не может совпадать с исходным — укажите другое имя")


def check_page(doc, page_no):
    if not 0 <= page_no - 1 < doc.page_count:
        sys.exit(f"Нет страницы {page_no} (в документе {doc.page_count})")
    return doc[page_no - 1]


def main():
    ap = argparse.ArgumentParser(description="PDF-редактор без водяных знаков")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("info"); p.add_argument("file")
    p = sub.add_parser("merge"); p.add_argument("files", nargs="+"); p.add_argument("-o", "--out", required=True)
    p = sub.add_parser("split"); p.add_argument("file"); p.add_argument("-o", "--outdir", default="pages")
    p = sub.add_parser("extract"); p.add_argument("file"); p.add_argument("-p", "--pages"); p.add_argument("-o", "--out", required=True)
    p = sub.add_parser("delete"); p.add_argument("file"); p.add_argument("-p", "--pages", required=True); p.add_argument("-o", "--out", required=True)
    p = sub.add_parser("rotate"); p.add_argument("file"); p.add_argument("-p", "--pages"); p.add_argument("-d", "--degrees", type=int, choices=[90,180,270], required=True); p.add_argument("-o", "--out", required=True)
    p = sub.add_parser("text"); p.add_argument("file"); p.add_argument("-t", "--text", required=True); p.add_argument("--page", type=int, default=1); p.add_argument("--x", type=float, default=72); p.add_argument("--y", type=float, default=72); p.add_argument("--size", type=float, default=12); p.add_argument("--color", default="0,0,0"); p.add_argument("-o", "--out", required=True)
    p = sub.add_parser("image"); p.add_argument("file"); p.add_argument("-i", "--image", required=True); p.add_argument("--page", type=int, default=1); p.add_argument("--x", type=float, default=72); p.add_argument("--y", type=float, default=72); p.add_argument("--w", type=float, default=200); p.add_argument("-o", "--out", required=True)
    p = sub.add_parser("encrypt"); p.add_argument("file"); p.add_argument("--password", required=True); p.add_argument("-o", "--out", required=True)
    p = sub.add_parser("decrypt"); p.add_argument("file"); p.add_argument("--password", required=True); p.add_argument("-o", "--out", required=True)

    a = ap.parse_args()

    if a.cmd == "info":
        d = open_pdf(a.file)
        print(f"Страниц: {d.page_count}; зашифрован: {bool(d.needs_pass)}")
        for i, pg in enumerate(d, 1):
            print(f"  стр.{i}: {pg.rect.width:.0f}x{pg.rect.height:.0f} пт")
    elif a.cmd == "merge":
        for f in a.files:
            open_pdf(f)
        out = fitz.open()
        for f in a.files:
            out.insert_pdf(fitz.open(f))
        out.save(a.out); print("OK:", a.out)
    elif a.cmd == "split":
        d = open_pdf(a.file)
        os.makedirs(a.outdir, exist_ok=True)
        for i in range(1, d.page_count+1):
            s = fitz.open(); s.insert_pdf(d, from_page=i-1, to_page=i-1)
            s.save(f"{a.outdir}/page_{i:03d}.pdf")
        print(f"OK: {d.page_count} файлов в {a.outdir}/")
    else:
        d = open_pdf(a.file)
        check_out(a.file, a.out)
        if a.cmd == "extract":
            out = fitz.open()
            for pn in pages(a.pages, d.page_count):
                out.insert_pdf(d, from_page=pn, to_page=pn)
            out.save(a.out)
        elif a.cmd == "delete":
            out = fitz.open(); out.insert_pdf(d)
            out.delete_pages(pages(a.pages, d.page_count))
            out.save(a.out)
        elif a.cmd == "rotate":
            for pn in pages(a.pages, d.page_count):
                d[pn].set_rotation((d[pn].rotation + a.degrees) % 360)
            d.save(a.out)
        elif a.cmd == "text":
            pg = check_page(d, a.page)
            try:
                r, g, b = [float(x) for x in a.color.split(',')]
            except ValueError:
                sys.exit(f"Не понял цвет «{a.color}» — нужен формат R,G,B (0-255), например: 255,0,0")
            if any(not 0 <= c <= 255 for c in (r, g, b)):
                sys.exit("Компоненты цвета должны быть в диапазоне 0-255")
            # insert_htmlbox поддерживает кириллицу и юникод
            pg.insert_htmlbox(fitz.Rect(a.x, a.y, a.x + pg.rect.width - a.x, a.y + a.size * 2),
                              f'<span style="font-size:{a.size}px; color:rgb({r:.0f},{g:.0f},{b:.0f})">{a.text}</span>')
            d.save(a.out)
        elif a.cmd == "image":
            pg = check_page(d, a.page)
            if not os.path.isfile(a.image):
                sys.exit(f"Картинка не найдена: {a.image}")
            rect = fitz.Rect(a.x, a.y, a.x + a.w, a.y + a.w)
            pg.insert_image(rect, filename=a.image)
            d.save(a.out)
        elif a.cmd == "encrypt":
            d.save(a.out, encryption=fitz.PDF_ENCRYPT_AES_256, owner_pw=a.password, user_pw=a.password)
        elif a.cmd == "decrypt":
            if not d.needs_pass:
                sys.exit("Файл не защищён паролем — расшифровывать нечего")
            if not d.authenticate(a.password):
                sys.exit("Неверный пароль")
            d.save(a.out)
        print("OK:", a.out)


if __name__ == "__main__":
    main()
