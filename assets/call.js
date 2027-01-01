// Opens the calendar for the free call in a window on this page. Without this
// script, or with a new-tab click, the link still works as a normal link.
;(function () {
  var address = 'https://cal.com/uncle-z/quick-chat'
  var id = document.documentElement.lang === 'id'
  var box

  function make(tag, name, text) {
    var e = document.createElement(tag)
    if (name) e.className = name
    if (text) e.textContent = text
    return e
  }

  function build() {
    box = make('dialog', 'callbox')
    box.setAttribute('aria-labelledby', 'callbox-title')
    var head = make('div', 'callbox-head')
    var title = make('h2', '', id ? 'Ngobrol gratis 15 menit' : 'Free 15-minute call')
    title.id = 'callbox-title'
    var close = make('button', 'callbox-close')
    close.type = 'button'
    close.setAttribute('aria-label', id ? 'Tutup' : 'Close')
    close.addEventListener('click', function () { box.close() })
    head.append(title, close)

    var body = make('div', 'callbox-body')
    var wait = make('p', 'callbox-wait', id ? 'Membuka kalender…' : 'Opening the calendar…')
    wait.setAttribute('role', 'status')
    var frame = make('iframe')
    frame.title = id ? 'Pilih waktu' : 'Pick a time'
    frame.addEventListener('load', function () { body.classList.add('ready') })
    frame.src = address + '?layout=month_view&theme=light'
    body.append(wait, frame)

    var foot = make('p', 'callbox-foot', id ? 'Kalender tidak terbuka? Tulis ke ' : 'Calendar not opening? Write to ')
    var mail = make('a', '', 'hello@uncle-z.com')
    mail.href = 'mailto:hello@uncle-z.com'
    foot.append(mail)

    box.append(head, body, foot)
    // A click on the dark area around the window closes it.
    box.addEventListener('click', function (e) { if (e.target === box) box.close() })
    box.addEventListener('close', function () { document.documentElement.classList.remove('has-callbox') })
    document.body.append(box)
  }

  document.addEventListener('click', function (e) {
    var link = e.target.closest && e.target.closest('a[href="' + address + '"]')
    if (!link || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || !window.HTMLDialogElement) return
    e.preventDefault()
    if (!box) build()
    document.documentElement.classList.add('has-callbox')
    box.showModal()
  })
})()
