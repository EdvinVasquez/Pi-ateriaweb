
from flask import Flask, request, redirect, session
import psycopg2
import os
from dotenv import load_dotenv

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Cargar .env (si existe) y leer configuración
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
WHATSAPP = "50249720566"
DIRECCION = "7 Avenida 4-12 zona 1, Guatemala"
TELEFONO = "50249720566"

UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def conectar():
    if not DATABASE_URL:
        raise RuntimeError(
            "DATABASE_URL no está configurada. Defina DATABASE_URL como "
            "postgresql://usuario:contraseña@host:puerto/base o exporte las variables "
            "PGUSER/PGPASSWORD/PGHOST/PGPORT/PGDATABASE."
        )
    try:
        return psycopg2.connect(DATABASE_URL)
    except psycopg2.OperationalError as e:
        # Re-lanzar con contexto más claro para facilitar el diagnóstico
        raise RuntimeError(f"Error al conectar a la base de datos: {e}") from e


# Flag que indica si la base de datos quedó inicializada correctamente
DB_READY = True


def db_unavailable_response():
    return (
        "<h1>Servicio temporalmente no disponible</h1>"
        "<p>No se ha podido conectar a la base de datos. Compruebe la variable "
        "de entorno <strong>DATABASE_URL</strong> o el fichero .env. "
        "Ejemplo: postgresql://usuario:contraseña@host:puerto/base</p>"
    )


try:
    with conectar() as con:
        cur = con.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS productos(
            id SERIAL PRIMARY KEY,
            nombre TEXT,
            precio INT,
            imagen TEXT,
            stock INT DEFAULT 0
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS pedidos(
            id SERIAL PRIMARY KEY,
            usuario TEXT,
            total INT,
            estado TEXT
        )
        """)

        con.commit()
except Exception as e:
    # No detener la aplicación: marcar la DB como no disponible y seguir
    DB_READY = False
    print(f"[WARNING] No se pudo inicializar la base de datos: {e}")


@app.route('/admin', methods=['GET','POST'])
def admin():
    if not DB_READY:
        return db_unavailable_response()

    if request.method == 'POST':
        if request.form['user'] == 'admin' and request.form['pass'] == '1234':
            session['admin'] = True

    if not session.get('admin'):
        return '''
        <h2>Admin Login</h2>
        <form method="post">
        <input name="user">
        <input name="pass" type="password">
        <button>Entrar</button>
        </form>
        '''

    con = conectar()
    cur = con.cursor()
    cur.execute("SELECT * FROM productos")
    productos = cur.fetchall()

    html = "<h1>Panel Admin</h1><a href='/agregar'>Agregar</a><br><br>"

    for p in productos:
        html += f"""
        {p[1]} Q{p[2]} Stock:{p[4]}
        <a href='/editar/{p[0]}'>Editar</a> |
        <a href='/eliminar/{p[0]}'>Eliminar</a><br>
        """

    html += "<br><a href='/tienda'>Ver tienda</a>"
    return html


@app.route('/agregar', methods=['GET','POST'])
def agregar():
    if not DB_READY:
        return db_unavailable_response()

    if not session.get('admin'):
        return redirect('/admin')

    if request.method == 'POST':
        file = request.files['imagen']
        path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(path)

        con = conectar()
        cur = con.cursor()
        cur.execute(
            "INSERT INTO productos(nombre,precio,imagen,stock) VALUES(%s,%s,%s,%s)",
            (
                request.form['nombre'],
                request.form['precio'],
                path,
                request.form['stock']
            )
        )
        con.commit()

        return redirect('/admin')

    return '''
    <h2>Agregar Producto</h2>
    <form method="post" enctype="multipart/form-data">
    Nombre:<input name="nombre"><br>
    Precio:<input name="precio"><br>
    Stock:<input name="stock"><br>
    Imagen:<input type="file" name="imagen"><br>
    <button>Guardar</button>
    </form>
    '''


@app.route('/tienda')
def tienda():
    buscar = request.args.get('buscar', '')

    con = conectar()
    cur = con.cursor()

    if buscar:
        cur.execute(
            "SELECT * FROM productos WHERE nombre ILIKE %s",
            ('%'+buscar+'%',)
        )
    else:
        cur.execute("SELECT * FROM productos")

    productos = cur.fetchall()

    html = f"""
    <style>
    body{{
        margin:0;
        font-family:Arial;
        background:url('https://i.imgur.com/9QZ7Z6y.jpg');
        background-size:cover;
    }}

    header{{
        background:#131921;
        color:white;
        padding:15px;
        display:flex;
        justify-content:space-between;
        align-items:center;
    }}

    nav a{{
        color:white;
        margin:10px;
        text-decoration:none;
    }}

    .grid{{
        display:grid;
        grid-template-columns:repeat(auto-fit,minmax(220px,1fr));
        gap:20px;
        padding:20px;
    }}

    .card{{
        background:white;
        padding:10px;
        border-radius:10px;
        text-align:center;
    }}

    img{{
        width:100%;
        height:200px;
        object-fit:cover;
    }}
    </style>

    <header>
        <h2>🎉 Piñatería</h2>

        <form>
            <input name="buscar" placeholder="Buscar productos">
        </form>

        <nav>
            <a href='/tienda'>Inicio</a>
            <a href='/admin'>Admin</a>
        </nav>
    </header>

    <div class='grid'>
    """

    for p in productos:
        link = f"https://wa.me/{WHATSAPP}?text=Hola quiero comprar {p[1]}"

        html += f"""
        <div class='card'>
            <img src='/{p[3]}'>
            <h3>{p[1]}</h3>
            <p>Q{p[2]}</p>
            <p>Stock:{p[4]}</p>

            <a href='{link}' target='_blank'>
                <button>WhatsApp</button>
            </a>
        </div>
        """

    html += "</div>"

    return html


@app.route('/ventas')
def ventas():
    if not DB_READY:
        return db_unavailable_response()

    con = conectar()
    cur = con.cursor()

    cur.execute("SELECT * FROM pedidos")
    pedidos = cur.fetchall()

    total = 0
    html = "<h1>Ventas</h1>"

    for p in pedidos:
        html += f"Cliente:{p[1]} Total:Q{p[2]} Estado:{p[3]}<br>"
        total += p[2]

    html += f"<h2>Total vendido Q{total}</h2>"

    return html


if __name__ == '__main__':
    app.run(debug=True)
