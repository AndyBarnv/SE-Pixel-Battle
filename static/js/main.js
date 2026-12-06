(function () {
  'use strict';

  /* ===== Локализация ===== */
  var I18N = {
    ru: {
      name_full: "Андрей\nБаранов",
      h1: "Привет!",
      intro: "Я Андрей Баранов. Люблю ставить себе перспективные цели и расти на пути к ним, решать интересные творческие и алгоритмические задачи. Я из Майкопа, столицы республики Адыгея, и сейчас живу в Санкт-Петербурге. Учусь программной инженерии на математико-механическом факультете СПбГУ.",
      been_title: "Где я был?",
      badge1: "2007 — 2025 · Майкоп",
      badge2: "2025 — н.в. · Санкт-Петербург, СПбГУ",
      bio1: "Я вырос в Майкопе — небольшом, но очень уютном и приятном для жизни городке на юге России, окружённом горными заснеженными вершинами. У меня три брата и две сестры, и в семье я младший. Мой папа — регент хора, и, хотя я не учился в музыкальной школе, как мои старшие братья и сестры, к музыке у меня особая привязанность. В целом я ценитель оригинальных идей, стиля и творчества и люблю планировать и продумывать даже мелкие детали во всех сферах своей жизни. Я учился в инженерном классе Лицея № 34, и в средних классах у меня появился интерес к программированию.",
      bio2: "Погружаясь в программную инженерию, я решил изучать это направление в университете в Санкт-Петербурге — городе, который долго манил меня своей историей, культурой и архитектурой. Так я поступил в СПбГУ, и я очень рад возможности развиваться и набираться опыта в таком месте.",
      hobbies_title: "Хобби",
      h_coffee: "Кофе",
      h_coffee_t: "Наслаждаюсь приготовлением спешелти-кофе и люблю открывать для себя новые сорта и методы заваривания.",
      h_run: "Бег",
      h_run_t: "Люблю выходить на пробежки, мечтаю пробежать полумарафон.",
      h_music: "Музыка",
      h_music_t: "Я уже упоминал о музыке :) Если подробнее, я люблю петь: несколько лет я пел в молодежном хоре и был вокалистом нашей с друзьями музыкальной группы. Я немного играю на гитаре и надеюсь когда-нибудь основательно погрузиться в мир музыкальной теории и освоить игру на фортепиано. В каждом моём дне находится время для музыки разных исполнителей, и вот лишь несколько из моих любимых:",
      h_books: "Книги",
      h_books_t: "Вдохновляюсь литературой и нахожу в книгах ключ к расширению своего внутреннего мира.",
      a_rach: "Сергей Рахманинов",
      b_idiot: "«Идиот»",
      b_idiot_a: "Ф. М. Достоевский",
      b_narnia: "«Хроники Нарнии»",
      b_narnia_a: "К. С. Льюис",
      b_lyubish: "«Любишь ли ты?»",
      b_lyubish_a: "А. В. Прокопенко",
      final: "Всё это, я надеюсь, помогает получить некоторое впечатление обо мне. И я верю, что, стремясь к вдохновляющим меня вещам, я смогу воплощать свои идеи в жизнь и больше открывать себя миру.",
      proj_title: "Мои проекты",
      proj_tag: "Backend · Go · Systems",
      p1_title: "Архиватор на базе алгоритма Хаффмана",
      p1_desc: "В рамках прохождения учебной практики во втором семестре я написал CLI архиватор на Go.",
      p2_title: "Курс по Go от ВК",
      p2_desc: "Мне нравится язык Go, и я хочу развиваться в бэкенд-разработке. Сейчас я прохожу курс от ВК, по окончании которого я завершу работу над сервисом для поиска фильмов.",
      p3_title: "HwProj",
      p3_desc: "Тема моей учебной практики в этом семестре — оптимизация LINQ-to-SQL запросов в системе HwProj. Сейчас в моём форке можно найти текущие изменения и оптимизации. И когда я закончу работу над этой учебной практикой, у меня появится первый проект, контрибьютером которого я стал.",
      contacts_title: "Контакты",
      toast: "Email скопирован в буфер обмена!"
    },
    en: {
      name_full: "Andrew\nBaranov",
      h1: "Hi there!",
      intro: "I'm Andrew Baranov. I enjoy setting ambitious goals and growing along the way by solving interesting creative and algorithmic problems. I'm originally from Maykop, the capital of the Republic of Adygea, and I currently live in Saint Petersburg. I'm studying Software Engineering at the Faculty of Mathematics and Mechanics at Saint Petersburg State University (SPbU).",
      been_title: "Where I've Been",
      badge1: "2007 — 2025 · Maykop",
      badge2: "2025 — Present · Saint Petersburg, SPbU",
      bio1: "I grew up in Maykop — a small, very cozy, and pleasant town in southern Russia, surrounded by snow-capped mountain peaks. I have three brothers and two sisters, and I'm the youngest in the family. My dad is a choir director, and even though I didn't attend music school like my older brothers and sisters, I have a special attachment for music. By the way, I am admirer of original ideas, style, and creativity, and I love planning and thinking through even the smallest details in every area of my life. I studied in the engineering track at Lyceum No. 34, and back in middle school, I developed an interest in programming.",
      bio2: "As I delved deeper into software engineering, I decided to pursue this degree at a university in Saint Petersburg — a city that had long drawn me in with its history, culture, and architecture. That's how I got into SPbU, and I'm truly grateful for the opportunity to grow and gain experience in a place like this.",
      hobbies_title: "Hobbies",
      h_coffee: "Coffee",
      h_coffee_t: "I enjoy making specialty coffee and love discovering new origins and brewing methods.",
      h_run: "Running",
      h_run_t: "I like going for runs and dream of running a half marathon.",
      h_music: "Music",
      h_music_t: "As I already mentioned, music is a big part of my life :) To be more specific, I love singing: for several years, I sang in a youth choir and was the vocalist in a band with my friends. I play a bit of guitar and hope to dive deep into music theory and learn the piano someday. Every day of mine makes room for music by various artists, and here are just a few of my favorites:",
      h_books: "Books",
      h_books_t: "I draw inspiration from literature and find in books the key to expanding my inner world.",
      a_rach: "Sergei Rachmaninoff",
      b_idiot: "The Idiot",
      b_idiot_a: "Fyodor Dostoevsky",
      b_narnia: "The Chronicles of Narnia",
      b_narnia_a: "C. S. Lewis",
      b_lyubish: "Do You Love?",
      b_lyubish_a: "A. V. Prokopenko",
      final: "All of this, I hope, gives you a glimpse into who I am. And I believe that by pursuing the things that inspire me, I'll be able to bring my ideas to life and open myself up more to the world.",
      proj_title: "Some things I've done",
      proj_tag: "Backend · Go · Systems",
      p1_title: "Huffman Algorithm CLI Archiver",
      p1_desc: "As part of my second-semester university internship, I built a CLI archiver in Go based on the static canonical Huffman algorithm.",
      p2_title: "VK Go Course Project",
      p2_desc: "I enjoy Go and want to grow in backend development. I am currently taking a course from VK, upon completion of which I will finish building a movie search backend service.",
      p3_title: "HwProj",
      p3_desc: "The topic of my internship this semester is optimizing LINQ-to-SQL queries in the HwProj system. My fork currently contains ongoing changes and optimizations, and once finished, it will be my first open-source contribution.",
      contacts_title: "Get in touch",
      toast: "Email copied to clipboard!"
    }
  };

  var langBtn = document.getElementById('langBtn');
  var themeBtn = document.getElementById('themeBtn');
  var toast = document.getElementById('toast');
  var toastTimer = null;
  var lang = 'ru';

  function applyLang(l) {
    lang = l;
    localStorage.setItem('lang', l);
    document.documentElement.lang = l;
    var nodes = document.querySelectorAll('[data-i18n]');
    for (var i = 0; i < nodes.length; i++) {
      var key = nodes[i].getAttribute('data-i18n');
      var val = I18N[l][key];
      if (val != null) nodes[i].textContent = val;
    }
    langBtn.textContent = (l === 'ru') ? 'EN' : 'RU';
  }

  langBtn.addEventListener('click', function () {
    applyLang(lang === 'ru' ? 'en' : 'ru');
  });

  /* ===== Тема ===== */
  var ICON_SUN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M19.1 4.9l-1.6 1.6M6.5 17.5l-1.6 1.6"/></svg>';
  var ICON_MOON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20.6 14.2A8.6 8.6 0 0 1 9.8 3.4a8.6 8.6 0 1 0 10.8 10.8Z"/></svg>';

  function applyTheme(t) {
    document.documentElement.setAttribute('data-theme', t);
    themeBtn.innerHTML = (t === 'dark') ? ICON_SUN : ICON_MOON;
  }

  themeBtn.addEventListener('click', function () {
    var next = (document.documentElement.getAttribute('data-theme') === 'dark') ? 'light' : 'dark';
    localStorage.setItem('theme', next);
    applyTheme(next);
  });

  var storedTheme = localStorage.getItem('theme');
  if (storedTheme === 'light' || storedTheme === 'dark') {
    applyTheme(storedTheme);
  } else {
    var mq = window.matchMedia('(prefers-color-scheme: dark)');
    applyTheme(mq.matches ? 'dark' : 'light');
    mq.addEventListener('change', function (e) {
      if (!localStorage.getItem('theme')) applyTheme(e.matches ? 'dark' : 'light');
    });
  }

  /* ===== Копирование email ===== */
  function showToast(msg) {
    toast.textContent = msg;
    toast.classList.add('show');
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove('show'); }, 2500);
  }

  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.left = '-9999px';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta);
  }

  document.getElementById('emailBtn').addEventListener('click', function () {
    var email = 'andybaranov07@gmail.com';
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(email).then(
        function () { showToast(I18N[lang].toast); },
        function () { fallbackCopy(email); showToast(I18N[lang].toast); }
      );
    } else {
      fallbackCopy(email);
      showToast(I18N[lang].toast);
    }
  });

  /* ===== Инициализация языка ===== */
  var storedLang = localStorage.getItem('lang');
  applyLang(storedLang === 'en' ? 'en' : 'ru');
})();
