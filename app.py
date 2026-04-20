import os
from flask import Flask, render_template, request, redirect, url_for, flash
import biblioteca_keydb as crud
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "clave_secreta_universidad_IV")


# --- RUTAS DE LA APLICACIÓN ---

@app.route('/')
def index():
    """Listado principal de libros"""
    libros = crud.ver_libros()
    return render_template('index.html', libros=libros)


@app.route('/agregar', methods=['GET', 'POST'])
def agregar():
    """Formulario para añadir un nuevo libro"""
    if request.method == 'POST':
        titulo = request.form.get('titulo')
        autor = request.form.get('autor')
        genero = request.form.get('genero')
        estado = request.form.get('estado')

        if titulo:
            crud.agregar_libro(titulo, autor, genero, estado)
            flash("✅ Libro añadido exitosamente a la biblioteca", "success")
            return redirect(url_for('index'))

        flash("❌ El título es un campo obligatorio", "danger")

    return render_template('formulario.html', libro=None)


@app.route('/editar/<id_libro>', methods=['GET', 'POST'])
def editar(id_libro):
    """Formulario dinámico para editar libro existente"""
    libros = crud.ver_libros()
    libro_actual = next((l for l in libros if l['id'] == id_libro), None)

    if not libro_actual:
        flash("❌ El libro no existe", "danger")
        return redirect(url_for('index'))

    if request.method == 'POST':
        crud.actualizar_libro(id_libro, 'titulo', request.form.get('titulo'))
        crud.actualizar_libro(id_libro, 'autor', request.form.get('autor'))
        crud.actualizar_libro(id_libro, 'genero', request.form.get('genero'))
        crud.actualizar_libro(id_libro, 'estado', request.form.get('estado'))
        flash("✅ Información del libro actualizada", "info")
        return redirect(url_for('index'))

    return render_template('formulario.html', libro=libro_actual)


@app.route('/eliminar_confirmar/<id_libro>')
def eliminar_confirmar(id_libro):
    """Vista intermedia de confirmación (Requisito Jinja2)"""
    libros = crud.ver_libros()
    libro = next((l for l in libros if l['id'] == id_libro), None)

    if not libro:
        flash("❌ No se encontró el libro a eliminar", "danger")
        return redirect(url_for('index'))

    return render_template('confirmar.html', libro=libro)


@app.route('/eliminar/ejecutar/<id_libro>')
def eliminar(id_libro):
    """Acción final de eliminación"""
    if crud.eliminar_libro(id_libro):
        flash("🗑️ El libro ha sido eliminado permanentemente", "warning")
    else:
        flash("❌ Error al intentar eliminar el libro", "danger")
    return redirect(url_for('index'))


@app.route('/buscar', methods=['GET'])
def buscar():
    """Búsqueda dinámica por criterios"""
    criterio = request.args.get('criterio', 'titulo')
    valor = request.args.get('valor', '')

    if valor:
        resultados = crud.buscar_libros(criterio, valor)
        return render_template('index.html', libros=resultados)

    return redirect(url_for('index'))


if __name__ == '__main__':
    # Ejecución del servidor Flask
    app.run(debug=True, port=5000)