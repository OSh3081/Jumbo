import { useRef, useState } from 'react'
import './App.css'

const services = [
  {
    number: '01',
    title: 'Crane rental',
    description:
      'The right crane for your site, schedule and lifting requirements, supported by a team that understands the work.',
    icon: 'crane',
  },
  {
    number: '02',
    title: 'Heavy lifting',
    description:
      'Carefully coordinated lifting support for heavy, oversized and critical loads across demanding environments.',
    icon: 'lift',
  },
  {
    number: '03',
    title: 'Erection & installation',
    description:
      'Practical lifting support to position, erect and install equipment and structures with care.',
    icon: 'structure',
  },
  {
    number: '04',
    title: 'Transportation',
    description:
      'Coordinated movement of equipment and loads, planned around access, route and site requirements.',
    icon: 'transport',
  },
  {
    number: '05',
    title: 'Project lifting solutions',
    description:
      'A considered approach to complex lifts, bringing equipment, people and planning together around your project.',
    icon: 'project',
  },
]

const equipment = [
  {
    number: '01',
    title: 'Demag CC 1800-1',
    type: 'Lattice-boom crawler crane',
    capacity: '300 MT / 330 US tons',
    boom: 'Main lattice boom · published SH configurations approx. 18–72 m; other configurations available. Model specifications, not Jumbo’s confirmed setup.',
    description: 'A 300 MT heavy-lift lattice-boom crawler crane designed for demanding industrial and infrastructure lifting applications.',
    image: '/images/equipment/demag-cc-1800-1.jpg',
    imageAlt: 'Demag CC 1800-1 crawler crane at an industrial site',
    featured: true,
  },
  {
    number: '02',
    title: 'American Hoist 7260',
    type: 'Lattice-boom crawler crane',
    capacity: '90 MT',
    boom: 'Lattice boom',
    description: 'A 90 MT lattice-boom crawler crane suited to demanding industrial and infrastructure lifting requirements.',
    image: '/images/equipment/american-hoist-7260.jpg',
    imageAlt: 'Yellow American Hoist 7260 crawler crane at an industrial site',
  },
]

const projects = [
  { image: '/images/projects/jumbo-american-hoist-7260-project.jpg', model: 'American Hoist 7260', caption: 'American Hoist 7260 carrying out lifting operations at an industrial fabrication plant.', alt: 'American Hoist 7260 crawler crane working beside a large industrial structure at a fabrication plant' },
  { image: '/images/projects/jumbo-demag-project-02.jpg', model: 'Demag CC 1800-1', caption: 'Demag CC 1800-1 carrying out heavy-lifting operations at a refinery plant.', alt: 'Demag CC 1800-1 crawler crane lifting a pipe at an industrial refinery' },
  { image: '/images/projects/jumbo-demag-project-01.jpg', model: 'Demag CC 1800-1', caption: 'Demag CC 1800-1 carrying out heavy-lifting operations at a cement plant.', alt: 'Demag crawler cranes lifting a large component beside a cement plant' },
  { image: '/images/projects/jumbo-american-hoist-project-04.jpg', model: 'American Hoist 7260', caption: 'American Hoist 7260 carrying out heavy-lifting operations at an industrial processing plant.', alt: 'American Hoist crawler crane lifting a pipe at an industrial processing plant' },
]

function ArrowIcon() {
  return (
    <svg aria-hidden="true" viewBox="0 0 20 20" fill="none">
      <path d="M4.5 15.5 15 5M6 5h9v9" stroke="currentColor" strokeWidth="1.6" />
    </svg>
  )
}

function ServiceIcon({ name }) {
  const paths = {
    crane: <><path d="M3 18h18M6 18V5h2v13M7 5h12M14 5v3l-2 2m2-2 2 2M18 5v4" /><path d="M17 9v4l1.5 1.5" /></>,
    lift: <><path d="M4 19h16M7 19V6h10v13M7 9h10M12 6V3m-2 0h4" /><path d="M12 10v6m-2-2 2 2 2-2" /></>,
    structure: <><path d="M4 19h16M6 19V5h12v14M6 9h12M10 5v14M14 5v14" /><path d="M4 5h16" /></>,
    transport: <><path d="M3 16V7h11v9M14 10h4l3 3v3h-7" /><circle cx="7" cy="17" r="2" /><circle cx="17" cy="17" r="2" /></>,
    project: <><path d="M4 19V6h16v13M2 19h20M8 6V3h8v3M8 10h8M8 14h5" /></>,
  }

  return (
    <svg className="service-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.35" strokeLinecap="round" strokeLinejoin="round">
      {paths[name]}
    </svg>
  )
}

function App() {
  const [menuOpen, setMenuOpen] = useState(false)
  const [quoteOpen, setQuoteOpen] = useState(false)
  const [quoteStatus, setQuoteStatus] = useState('idle')
  const [quoteError, setQuoteError] = useState('')
  const [activeProject, setActiveProject] = useState(0)
  const swipeStart = useRef(null)
  const menuToggleRef = useRef(null)

  const changeProject = (direction) => setActiveProject((index) => (index + direction + projects.length) % projects.length)

  const closeMenu = () => setMenuOpen(false)

  const submitEnquiry = async (event) => {
    event.preventDefault()
    const form = event.currentTarget
    setQuoteStatus('submitting')
    setQuoteError('')
    const formData = new FormData(form)
    const payload = Object.fromEntries(formData.entries())

    try {
      const apiBaseUrl = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/+$/, '').replace(/\/api$/i, '')
      const response = await fetch(`${apiBaseUrl}/api/enquiries`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      if (!response.ok) {
        const result = await response.json().catch(() => ({}))
        throw new Error(result.detail || 'We could not submit your enquiry. Please try again.')
      }
      form.reset()
      setQuoteStatus('success')
    } catch (error) {
      setQuoteError(error instanceof Error ? error.message : 'Something went wrong. Please try again.')
      setQuoteStatus('error')
    }
  }

  return (
    <>
      <header
        className={`site-header${menuOpen ? ' menu-open' : ''}`}
        onKeyDown={(event) => {
          if (menuOpen && event.key === 'Escape') {
            closeMenu()
            menuToggleRef.current?.focus()
          }
        }}
      >
        <div className="header-inner">
          <a className="brand" href="#home" aria-label="Jumbo home" onClick={closeMenu}>
            <img src="/branding/jumbo-primary-logo-dark.svg" alt="Jumbo Lifting Solutions" />
          </a>

          <button
            ref={menuToggleRef}
            className={`menu-toggle${menuOpen ? ' is-open' : ''}`}
            type="button"
            aria-label={menuOpen ? 'Close navigation menu' : 'Open navigation menu'}
            aria-expanded={menuOpen}
            aria-controls="main-navigation"
            onClick={() => setMenuOpen((open) => !open)}
          >
            <span />
            <span />
          </button>

          <nav
            id="main-navigation"
            className={menuOpen ? 'main-navigation is-open' : 'main-navigation'}
            aria-label="Main navigation"
          >
            <a href="#home" onClick={closeMenu}>Home</a>
            <a href="#about" onClick={closeMenu}>About</a>
            <a href="#services" onClick={closeMenu}>Services</a>
            <a href="#equipment" onClick={closeMenu}>Equipment</a>
            <a href="#projects" onClick={closeMenu}>Projects</a>
            <a href="#contact" onClick={closeMenu}>Contact</a>
            <a className="nav-quote" href="#contact" onClick={closeMenu}>Get a Quote <ArrowIcon /></a>
          </nav>
        </div>
      </header>

      <main>
        <section className="hero" id="home" aria-labelledby="hero-title">
          <div className="hero-visual" aria-hidden="true">
            {/* Temporary representative imagery; replace with Jumbo photography when available. */}
            <img
              src="/images/hero/crane-hero-placeholder.png"
              alt=""
              fetchPriority="high"
            />
          </div>
          <div className="hero-copy">
            <p className="eyebrow"><span className="eyebrow-mark" /> Strength you can rely on</p>
            <h1 id="hero-title">Reliable lifting solutions. <span>Built for every challenge.</span></h1>
            <p className="hero-description">
              Dependable crane rental and lifting solutions for demanding projects. Jumbo brings the equipment, coordination and care your next lift calls for.
            </p>
            <div className="hero-actions">
              <a className="button hero-primary" href="#contact">Request a Quote <ArrowIcon /></a>
              <a className="button hero-secondary" href="#equipment">Explore Our Fleet <ArrowIcon /></a>
            </div>
            <div className="hero-note">
              <span className="hero-note-rule" />
              <p>Planned with purpose.<br /><strong>Delivered with confidence.</strong></p>
            </div>
          </div>
          <div className="hero-bottomline"><span>JUMBO LIFTING SOLUTIONS</span><span>01 / 05</span></div>
        </section>

        <section className="intro-section section-wrap" id="about" aria-labelledby="about-title">
          <div className="section-kicker"><span>01</span><span className="kicker-line" /> ABOUT JUMBO</div>
          <div className="intro-content">
            <div className="intro-copy-column">
              <h2 id="about-title">The strength behind <span>every lift.</span></h2>
              <div className="intro-heading-rule" aria-hidden="true" />
              <div className="intro-copy">
                <p>Every project has its own demands. Jumbo provides reliable crane rental and lifting solutions that help teams move heavy loads with confidence.</p>
                <p>From equipment selection to on-site coordination, we work with your requirements in mind—so every lift starts with a clear plan.</p>
                <a className="text-link text-link-dark" href="#contact">Get to know Jumbo <ArrowIcon /></a>
              </div>
            </div>
            <figure className="about-visual">
              <img
                src="/images/equipment/american-hoist-7260.jpg"
                alt="American Hoist 7260 crawler crane at an industrial site"
                loading="lazy"
                decoding="async"
              />
              <figcaption>American Hoist 7260 crawler crane</figcaption>
            </figure>
          </div>
          <div className="intro-ribbon"><span>Strength You Can Rely On</span><span className="ribbon-accent" /><span>Planning · Equipment · Execution</span></div>
        </section>

        <section className="services-section" id="services" aria-labelledby="services-title">
          <div className="section-wrap">
            <div className="section-heading">
              <div>
                <div className="section-kicker"><span>02</span><span className="kicker-line" /> WHAT WE DO</div>
                <h2 id="services-title">Lifting support, <span>made practical.</span></h2>
              </div>
              <p>From a single crane rental to coordinated project lifting, we help you find the right way forward.</p>
            </div>
            <div className="services-list">
              {services.map((service) => (
                <article className="service-row" key={service.number}>
                  <span className="service-row-number">{service.number}</span>
                  <span className="service-row-icon"><ServiceIcon name={service.icon} /></span>
                  <div className="service-row-copy">
                    <h3>{service.title}</h3>
                    <p>{service.description}</p>
                  </div>
                  <a className="service-row-link" href="#contact" aria-label={`Discuss ${service.title.toLowerCase()} with Jumbo`}><ArrowIcon /></a>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section className="equipment-section section-wrap" id="equipment" aria-labelledby="equipment-title">
          <div className="section-kicker"><span>03</span><span className="kicker-line" /> OUR EQUIPMENT</div>
          <div className="section-heading equipment-heading">
            <div><h2 id="equipment-title">The right machine <span>for the lift.</span></h2></div>
            <p>Equipment is selected around your load, access and site conditions. Final capacities and configurations are confirmed for each requirement.</p>
          </div>
          <div className="equipment-showcase">
            {equipment.map((item) => (
              <article className={`equipment-item${item.featured ? ' equipment-item-featured' : ''}`} key={item.number}>
                <figure className="equipment-visual">
                  <img src={item.image} alt={item.imageAlt} loading="lazy" decoding="async" />
                </figure>
                <div className="equipment-item-copy">
                  <div className="equipment-item-heading">
                    <span className="equipment-item-number">{item.number}</span>
                    <div>
                      <p className="equipment-type">{item.type}</p>
                      <h3>{item.title}</h3>
                    </div>
                  </div>
                  <p className="equipment-capacity">{item.capacity}</p>
                  <dl>
                    <div><dt>Boom</dt><dd>{item.boom}</dd></div>
                  </dl>
                  <p className="equipment-description">{item.description}</p>
                  <a className="button equipment-quote" href="#contact">Request a Quote <ArrowIcon /></a>
                </div>
              </article>
            ))}
          </div>
          <p className="equipment-footnote"><span>+</span> Need a specific capacity or configuration? Tell us about the lift and we’ll help scope the requirement.</p>
        </section>

        <section className="projects-section" id="projects" aria-labelledby="projects-title">
          <div className="projects-inner section-wrap">
            <div className="section-kicker section-kicker-light"><span>04</span><span className="kicker-line" /> PROJECTS</div>
            <div className="projects-carousel" aria-roledescription="carousel" aria-label="Jumbo project portfolio"
              tabIndex="0"
              onKeyDown={(event) => {
                if (event.key === 'ArrowLeft') { event.preventDefault(); changeProject(-1) }
                if (event.key === 'ArrowRight') { event.preventDefault(); changeProject(1) }
              }}
              onPointerDown={(event) => {
                if (event.target.closest('button')) return
                swipeStart.current = { x: event.clientX, y: event.clientY }
                event.currentTarget.setPointerCapture(event.pointerId)
              }}
              onPointerUp={(event) => {
                if (!swipeStart.current) return
                const dx = event.clientX - swipeStart.current.x
                const dy = event.clientY - swipeStart.current.y
                if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy)) changeProject(dx < 0 ? 1 : -1)
                swipeStart.current = null
              }}
              onPointerCancel={() => { swipeStart.current = null }}>
              <figure className="projects-visual" aria-live="polite">
                <img src={projects[activeProject].image} alt={projects[activeProject].alt} loading="lazy" decoding="async" draggable="false" />
              </figure>
              <div className="projects-content">
                <h2 id="projects-title">{projects[activeProject].model}</h2>
                <p className="projects-caption">{projects[activeProject].caption}</p>
                <div className="projects-controls">
                  <button className="project-arrow" type="button" aria-label="Previous project" onClick={() => changeProject(-1)}><span aria-hidden="true">←</span></button>
                  <div className="project-pagination" role="group" aria-label="Choose a project">
                    {projects.map((project, index) => <button key={project.image} type="button" aria-label={`Show project ${index + 1}: ${project.model}`} aria-current={activeProject === index ? 'true' : undefined} className={activeProject === index ? 'is-active' : ''} onClick={() => setActiveProject(index)} />)}
                  </div>
                  <button className="project-arrow" type="button" aria-label="Next project" onClick={() => changeProject(1)}><span aria-hidden="true">→</span></button>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="contact-section section-wrap" id="contact" aria-labelledby="contact-title">
          <div className="contact-title-block">
            <div className="section-kicker"><span>05</span><span className="kicker-line" /> START A CONVERSATION</div>
            <h2 id="contact-title">Let’s plan <span>your next lift.</span></h2>
            <p>Tell us a little about your project. We’ll help you explore the lifting solution that fits.</p>
          </div>
          <a
            className="button button-primary contact-cta"
            href="#contact"
            aria-expanded={quoteOpen}
            aria-controls="quote-form"
            onClick={() => setQuoteOpen((open) => !open)}
          >
            {quoteOpen ? 'Close enquiry form' : 'Get a Quote'} <ArrowIcon />
          </a>
          {quoteOpen && (
            <div className="quote-form-wrap" id="quote-form">
              {quoteStatus === 'success' ? (
                <div className="quote-feedback" role="status">
                  <strong>Thank you for getting in touch.</strong>
                  <span>Your enquiry has been received. Our team will follow up with you.</span>
                  <button type="button" className="text-link text-link-dark" onClick={() => setQuoteStatus('idle')}>Send another enquiry</button>
                </div>
              ) : (
                <form className="quote-form" onSubmit={submitEnquiry}>
                  <div className="quote-fields">
                    <label>Name <span>*</span><input name="name" autoComplete="name" required minLength="2" maxLength="120" /></label>
                    <label>Email <span>*</span><input name="email" type="email" autoComplete="email" required maxLength="254" /></label>
                    <label>Company <input name="company" autoComplete="organization" maxLength="160" /></label>
                    <label>Phone <input name="phone" type="tel" autoComplete="tel" maxLength="40" /></label>
                    <label>Project location <input name="location" autoComplete="address-level2" maxLength="200" /></label>
                    <label className="quote-field-wide">Equipment or lifting requirements <span>*</span><textarea name="requirements" required minLength="5" maxLength="2000" rows="3" /></label>
                    <label className="quote-field-wide">Additional details <textarea name="details" maxLength="4000" rows="3" /></label>
                    <label className="quote-honeypot" aria-hidden="true" tabIndex="-1">Website<input name="website" tabIndex="-1" autoComplete="off" /></label>
                  </div>
                  {quoteStatus === 'error' && <p className="quote-error" role="alert">{quoteError}</p>}
                  <button className="button button-primary quote-submit" type="submit" disabled={quoteStatus === 'submitting'}>
                    {quoteStatus === 'submitting' ? 'Sending…' : 'Send enquiry'} <ArrowIcon />
                  </button>
                  <p className="quote-required-note">Fields marked <span>*</span> are required.</p>
                </form>
              )}
            </div>
          )}
        </section>
      </main>

      <footer className="site-footer">
        <div className="footer-main section-wrap">
          <a className="footer-brand" href="#home"><img src="/branding/jumbo-primary-logo-dark.svg" alt="Jumbo Lifting Solutions" /></a>
          <p>Reliable lifting solutions.<br />Built for every challenge.</p>
          <nav aria-label="Footer navigation">
            <a href="#about">About</a><a href="#services">Services</a><a href="#equipment">Equipment</a><a href="#projects">Projects</a><a href="#contact">Contact</a>
          </nav>
        </div>
        <div className="footer-bottom section-wrap"><span>© {new Date().getFullYear()} Jumbo Lifting Solutions</span><span>Strength You Can Rely On</span></div>
      </footer>
    </>
  )
}

export default App
