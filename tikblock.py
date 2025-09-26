import os
import psycopg2
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import logging

# Configuración
BOT_TOKEN = os.environ['8418927423:AAGsJ2YyJtZbgtrsYxtbib3wSMrk4LFZHJY']
DATABASE_URL = os.environ['DATABASE_URL']

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Conexión a PostgreSQL
def get_db_connection():
    conn = psycopg2.connect(DATABASE_URL, sslmode='require')
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id SERIAL PRIMARY KEY,
            nombre_usuario TEXT NOT NULL,
            telefono TEXT NOT NULL UNIQUE,
            link_tiktok TEXT NOT NULL,
            status TEXT DEFAULT 'operativo',
            fecha_bloqueo TEXT,
            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Base de datos inicializada")

# Comando /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_text(
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"<b>⽷ | Welcome:</b> <code>{user.first_name}</code>\n"
        f"<b>⽷ | User ID:</b> <code>{user.id}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"<b>Commands:</b>\n"
        f"• /tik name phone link\n"
        f"• /status - User list\n" 
        f"• /block phone - Block number\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"<b>#tiktokbot -</b> <a href=\"https://t.me/deyerteqx\">@developer</a> <b>developer</b> ⽷",
        parse_mode='HTML'
    )

# Comando /tik - Añadir usuario
async def add_tiktok_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args or len(context.args) < 3:
        await update.message.reply_text(
            "━━━━━━━━━━━━━━━━━━━━\n"
            "<b>⽷ | Error:</b> <code>INVALID FORMAT</code>\n"
            "<b>⽷ | Usage:</b> <code>/tik name phone link</code>\n"
            "<b>⽷ | Example:</b> <code>/tik juan 3411234567 https://tiktok.com/@juan</code>\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "<b>#tiktokbot -</b> <a href=\"https://t.me/deyerteqx\">@developer</a> <b>developer</b> ⽷",
            parse_mode='HTML'
        )
        return
    
    nombre = context.args[0]
    telefono = context.args[1]
    link = ' '.join(context.args[2:])
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "INSERT INTO usuarios (nombre_usuario, telefono, link_tiktok, status) VALUES (%s, %s, %s, %s)",
            (nombre, telefono, link, 'operativo')
        )
        conn.commit()
        
        await update.message.reply_text(
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"<b>⽷ | Action:</b> <code>USER ADDED</code>\n"
            f"<b>⽷ | Name:</b> <code>{nombre}</code>\n"
            f"<b>⽷ | Phone:</b> <code>{telefono}</code>\n"
            f"<b>⽷ | Status:</b> <code>OPERATIVE</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"<b>#tiktokbot -</b> <a href=\"https://t.me/deyerteqx\">@developer</a> <b>developer</b> ⽷",
            parse_mode='HTML'
        )
        
    except psycopg2.IntegrityError:
        await update.message.reply_text(
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"<b>⽷ | Error:</b> <code>DUPLICATE PHONE</code>\n"
            f"<b>⽷ | Phone:</b> <code>{telefono}</code>\n"
            f"<b>⽷ | Message:</b> <code>Phone already exists</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"<b>#tiktokbot -</b> <a href=\"https://t.me/deyerteqx\">@developer</a> <b>developer</b> ⽷",
            parse_mode='HTML'
        )
    except Exception as e:
        await update.message.reply_text(
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"<b>⽷ | Error:</b> <code>DATABASE ERROR</code>\n"
            f"<b>⽷ | Message:</b> <code>{str(e)}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"<b>#tiktokbot -</b> <a href=\"https://t.me/deyerteqx\">@developer</a> <b>developer</b> ⽷",
            parse_mode='HTML'
        )
    finally:
        conn.close()

# Comando /status - Mostrar usuarios
async def show_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT nombre_usuario, telefono, status FROM usuarios ORDER BY nombre_usuario")
    usuarios = cursor.fetchall()
    conn.close()
    
    if not usuarios:
        await update.message.reply_text(
            "━━━━━━━━━━━━━━━━━━━━\n"
            "<b>⽷ | Status:</b> <code>NO USERS</code>\n"
            "<b>⽷ | Message:</b> <code>Use /tik to add first user</code>\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "<b>#tiktokbot -</b> <a href=\"https://t.me/deyerteqx\">@developer</a> <b>developer</b> ⽷",
            parse_mode='HTML'
        )
        return
    
    # Crear botonera
    keyboard = []
    for usuario in usuarios:
        nombre, telefono, status = usuario
        emoji = "🟢" if status == 'operativo' else "🔴"
        
        keyboard.append([InlineKeyboardButton(
            f"{emoji} {nombre}", 
            callback_data=f"user_{telefono}"
        )])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    total_usuarios = len(usuarios)
    operativos = len([u for u in usuarios if u[2] == 'operativo'])
    bloqueados = len([u for u in usuarios if u[2] == 'bloqueado'])
    
    await update.message.reply_text(
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"<b>⽷ | Users:</b> <code>{total_usuarios}</code>  |  <b>Active:</b> <code>{operativos}</code>\n"
        f"<b>⽷ | Blocked:</b> <code>{bloqueados}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"<b>#tiktokbot -</b> <a href=\"https://t.me/deyerteqx\">@developer</a> <b>developer</b> ⽷",
        reply_markup=reply_markup,
        parse_mode='HTML'
    )

# Manejar clicks en botones
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data.startswith('user_'):
        telefono = query.data.replace('user_', '')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT nombre_usuario, telefono, link_tiktok, status, fecha_bloqueo, fecha_creacion FROM usuarios WHERE telefono = %s",
            (telefono,)
        )
        usuario = cursor.fetchone()
        conn.close()
        
        if usuario:
            nombre, telefono, link, status, fecha_bloqueo, fecha_creacion = usuario
            
            estado = "OPERATIVE" if status == 'operativo' else "BLOCKED"
            fecha_creacion_texto = fecha_creacion.strftime("%Y-%m-%d") if fecha_creacion else "N/A"
            fecha_bloqueo_texto = fecha_bloqueo if fecha_bloqueo else "Not blocked"
            
            mensaje = (
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"<b>⽷ | User:</b> <code>{nombre}</code>  |  <code>{telefono}</code>\n"
                f"<b>⽷ | Status:</b> <code>{estado}</code>\n"
                f"<b>⽷ | Registered:</b> <code>{fecha_creacion_texto}</code>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"<b>⽷ | TikTok:</b> <code>{link}</code>\n"
                f"<b>⽷ | Block Date:</b> <code>{fecha_bloqueo_texto}</code>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"<b>#tiktokbot -</b> <a href=\"https://t.me/deyerteqx\">@developer</a> <b>developer</b> ⽷"
            )
            
            keyboard = [[InlineKeyboardButton("↩️ Back to list", callback_data="back_to_list")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(
                mensaje, 
                reply_markup=reply_markup,
                parse_mode='HTML'
            )
    
    elif query.data == 'back_to_list':
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT nombre_usuario, telefono, status FROM usuarios ORDER BY nombre_usuario")
        usuarios = cursor.fetchall()
        conn.close()
        
        keyboard = []
        for usuario in usuarios:
            nombre, telefono, status = usuario
            emoji = "🟢" if status == 'operativo' else "🔴"
            keyboard.append([InlineKeyboardButton(f"{emoji} {nombre}", callback_data=f"user_{telefono}")])
        
        total_usuarios = len(usuarios)
        operativos = len([u for u in usuarios if u[2] == 'operativo'])
        bloqueados = len([u for u in usuarios if u[2] == 'bloqueado'])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"<b>⽷ | Users:</b> <code>{total_usuarios}</code>  |  <b>Active:</b> <code>{operativos}</code>\n"
            f"<b>⽷ | Blocked:</b> <code>{bloqueados}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"<b>#tiktokbot -</b> <a href=\"https://t.me/deyerteqx\">@developer</a> <b>developer</b> ⽷",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )

# Comando /block - Bloquear número
async def block_number(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args or len(context.args) < 1:
        await update.message.reply_text(
            "━━━━━━━━━━━━━━━━━━━━\n"
            "<b>⽷ | Error:</b> <code>INVALID FORMAT</code>\n"
            "<b>⽷ | Usage:</b> <code>/block phone</code>\n"
            "<b>⽷ | Example:</b> <code>/block 3411234567</code>\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "<b>#tiktokbot -</b> <a href=\"https://t.me/deyerteqx\">@developer</a> <b>developer</b> ⽷",
            parse_mode='HTML'
        )
        return
    
    telefono = context.args[0]
    fecha_bloqueo = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT nombre_usuario FROM usuarios WHERE telefono = %s", (telefono,))
    usuario = cursor.fetchone()
    
    if not usuario:
        await update.message.reply_text(
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"<b>⽷ | Error:</b> <code>USER NOT FOUND</code>\n"
            f"<b>⽷ | Phone:</b> <code>{telefono}</code>\n"
            f"<b>⽷ | Message:</b> <code>Phone not registered</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"<b>#tiktokbot -</b> <a href=\"https://t.me/deyerteqx\">@developer</a> <b>developer</b> ⽷",
            parse_mode='HTML'
        )
        conn.close()
        return
    
    cursor.execute(
        "UPDATE usuarios SET status = 'bloqueado', fecha_bloqueo = %s WHERE telefono = %s",
        (fecha_bloqueo, telefono)
    )
    conn.commit()
    conn.close()
    
    await update.message.reply_text(
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"<b>⽷ | Action:</b> <code>NUMBER BLOCKED</code>\n"
        f"<b>⽷ | Phone:</b> <code>{telefono}</code>\n"
        f"<b>⽷ | User:</b> <code>{usuario[0]}</code>\n"
        f"<b>⽷ | Time:</b> <code>{fecha_bloqueo}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"<b>#tiktokbot -</b> <a href=\"https://t.me/deyerteqx\">@developer</a> <b>developer</b> ⽷",
        parse_mode='HTML'
    )

def main():
    # Inicializar base de datos
    init_db()
    
    # Crear aplicación
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("tik", add_tiktok_user))
    application.add_handler(CommandHandler("status", show_status))
    application.add_handler(CommandHandler("block", block_number))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # Iniciar bot
    print("🤖 Bot iniciado en Railway...")
    application.run_polling()

if __name__ == '__main__':
    main()