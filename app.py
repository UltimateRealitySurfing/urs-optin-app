from flask import Flask, request, jsonify, render_template_string, redirect
import requests
import os

app = Flask(__name__)

# ─────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────
SYSTEME_API_KEY = "pbdid27698v2tva7eqy6fgyj749pm52u7brvnf9ptt08uhdyla6xi2zc4ywm23h2"
SYSTEME_API_BASE = "https://api.systeme.io/api"
WORKSHEET_TAG_ID = 1975407  # "Downloaded Worksheet - URS" tag

# CDN URLs for assets
WORKSHEET_PDF_URL = "https://files.manuscdn.com/user_upload_by_module/session_file/310519663552922182/KGBDQJtRLEPhGoVz.pdf"
LOGO_URL = "https://files.manuscdn.com/user_upload_by_module/session_file/310519663552922182/EnBMEydnyvRAFsDj.png"
DANIEL_URL = "https://files.manuscdn.com/user_upload_by_module/session_file/310519663552922182/IpvOQKIQzhHOtgOY.png"
WORKSHEET_PREVIEW_URL = "https://files.manuscdn.com/user_upload_by_module/session_file/310519663552922182/ZWWQLtcizYDkJmfM.png"

# Placeholder for Reality Unlocked checkout URL (update when systeme.io order form is live)
REALITY_UNLOCKED_URL = "/reality-unlocked"

# ─────────────────────────────────────────────
# OPT-IN PAGE HTML
# ─────────────────────────────────────────────
OPTIN_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Designing Your Perfect Reality - Free Worksheet | Ultimate Reality Surfing</title>
  <meta name="description" content="Download the free 'Designing Your Perfect Reality' worksheet and discover what your passion is in life. Start manifesting your perfect reality today.">
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { font-family: 'Arial', sans-serif; background: #f0f4f8; }

    /* HEADER */
    .header {
      background: linear-gradient(135deg, #1a3a6b 0%, #0d2347 100%);
      padding: 18px 30px;
      text-align: center;
      border-bottom: 4px solid #d4af37;
    }
    .header img.logo { max-height: 75px; max-width: 280px; object-fit: contain; }
    .header h1 {
      color: #ffffff;
      font-size: 26px;
      font-weight: 700;
      margin-top: 10px;
      text-transform: uppercase;
      letter-spacing: 1px;
    }
    .header h1 span { color: #f5d020; }

    /* MAIN CONTENT */
    .main-container {
      max-width: 1080px;
      margin: 0 auto;
      padding: 40px 20px;
      display: flex;
      gap: 36px;
      align-items: flex-start;
    }

    /* LEFT COLUMN */
    .left-col { flex: 1.3; }
    .left-col h2 {
      font-size: 30px;
      font-weight: 800;
      color: #1a1a1a;
      line-height: 1.25;
      margin-bottom: 18px;
    }
    .left-col h2 span { color: #1a3a6b; }
    .left-col .subhead {
      font-size: 16px;
      color: #444;
      margin-bottom: 20px;
      line-height: 1.6;
      font-style: italic;
    }
    .left-col p {
      font-size: 15px;
      color: #555;
      line-height: 1.75;
      margin-bottom: 16px;
    }
    .worksheet-img {
      width: 100%;
      max-width: 380px;
      border: 3px solid #d4af37;
      border-radius: 8px;
      box-shadow: 0 6px 20px rgba(0,0,0,0.15);
      margin: 20px 0;
    }
    .bullets { list-style: none; margin: 20px 0; }
    .bullets li {
      font-size: 15px;
      color: #333;
      padding: 8px 0 8px 32px;
      position: relative;
      border-bottom: 1px solid #eee;
    }
    .bullets li:before {
      content: "✓";
      position: absolute;
      left: 0;
      color: #27ae60;
      font-weight: 900;
      font-size: 17px;
    }

    /* RIGHT COLUMN */
    .right-col { flex: 1; min-width: 300px; }
    .form-box {
      background: linear-gradient(160deg, #1a3a6b 0%, #0d2347 100%);
      border-radius: 12px;
      padding: 30px 28px;
      box-shadow: 0 10px 40px rgba(0,0,0,0.25);
      position: sticky;
      top: 20px;
    }
    .form-box h3 {
      color: #f5d020;
      font-size: 18px;
      font-weight: 800;
      text-align: center;
      text-transform: uppercase;
      letter-spacing: 1px;
      margin-bottom: 20px;
      line-height: 1.4;
    }
    .quote-box {
      background: rgba(255,255,255,0.08);
      border-left: 4px solid #d4af37;
      padding: 14px 16px;
      border-radius: 6px;
      margin-bottom: 20px;
    }
    .quote-box .quote-label {
      color: #f5d020;
      font-size: 13px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 1px;
      margin-bottom: 8px;
    }
    .quote-box p {
      color: #e8e8e8;
      font-size: 13px;
      line-height: 1.6;
      font-style: italic;
    }
    .quote-box .attribution {
      color: #aaa;
      font-size: 12px;
      margin-top: 8px;
      font-style: normal;
    }
    .daniel-img {
      width: 80px;
      height: 80px;
      border-radius: 50%;
      border: 3px solid #d4af37;
      object-fit: cover;
      display: block;
      margin: 0 auto 16px;
    }
    .form-group { margin-bottom: 14px; }
    .form-group label {
      display: block;
      color: #ccc;
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 1px;
      margin-bottom: 6px;
    }
    .form-group input {
      width: 100%;
      padding: 13px 16px;
      border: 2px solid rgba(255,255,255,0.15);
      border-radius: 6px;
      background: rgba(255,255,255,0.1);
      color: #fff;
      font-size: 15px;
      outline: none;
      transition: border-color 0.2s;
    }
    .form-group input::placeholder { color: rgba(255,255,255,0.4); }
    .form-group input:focus { border-color: #d4af37; }
    .cta-btn {
      width: 100%;
      padding: 16px;
      background: linear-gradient(135deg, #27ae60 0%, #1e8449 100%);
      color: white;
      border: none;
      border-radius: 8px;
      font-size: 17px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 1px;
      cursor: pointer;
      margin-top: 8px;
      box-shadow: 0 4px 14px rgba(39,174,96,0.4);
      transition: transform 0.1s, box-shadow 0.1s;
    }
    .cta-btn:hover {
      transform: translateY(-2px);
      box-shadow: 0 6px 20px rgba(39,174,96,0.5);
    }
    .privacy-note {
      color: rgba(255,255,255,0.4);
      font-size: 11px;
      text-align: center;
      margin-top: 12px;
    }
    .error-msg {
      background: #e74c3c;
      color: white;
      padding: 10px 14px;
      border-radius: 6px;
      font-size: 13px;
      margin-bottom: 14px;
      text-align: center;
    }

    /* FOOTER */
    .footer {
      background: #1a1a1a;
      color: #666;
      text-align: center;
      padding: 20px;
      font-size: 12px;
    }
    .footer a { color: #888; text-decoration: none; }

    /* RESPONSIVE */
    @media (max-width: 768px) {
      .main-container { flex-direction: column; }
      .right-col { width: 100%; }
      .form-box { position: static; }
      .left-col h2 { font-size: 24px; }
      .header h1 { font-size: 20px; }
    }
  </style>
</head>
<body>
  <div class="header">
    <img src="{{ logo_url }}" alt="Ultimate Reality Surfing" class="logo">
    <h1>Discover What <span>Your Passion Is In Life</span></h1>
  </div>

  <div class="main-container">
    <!-- LEFT COLUMN -->
    <div class="left-col">
      <h2>Free Worksheet To <span>Transform Your Life</span> To Your New Perfect Reality</h2>
      <p class="subhead">
        Simple thing that anyone can do... but no one ever does... <em>Put it on paper.</em>
        Download the free worksheet now.
      </p>
      <img src="{{ worksheet_preview_url }}" alt="Designing Your Perfect Reality Worksheet" class="worksheet-img">
      <p>
        With this amazing 3-page worksheet, you will be guided through the right questions to
        <strong>design your new perfect reality</strong>, putting it down in writing — and then
        you'll start getting the results you want quickly!
      </p>
      <p>
        The reason for giving this to you for free is because we want everyone to succeed in
        transformation. When you actually see real results from this free worksheet, we know
        that those who see the value may eventually join the <strong>Ultimate Reality Surfing Family</strong>,
        building a community together as we gain mastery over surfing the ups and downs of the waves of reality.
      </p>
      <p><em>Peace &amp; Love! And Light!</em></p>
      <ul class="bullets">
        <li><strong>Designing Your Perfect Reality Worksheet</strong> — Most haven't taken this step. You will.</li>
        <li><strong>Discover your dream goals</strong> — Start living your dreams quickly and with clarity.</li>
        <li><strong>What will your new perfect life feel like?</strong> — Experience it right now, on paper.</li>
        <li><strong>Unlock the Law of Attraction</strong> — Write it down and watch the universe respond.</li>
        <li><strong>100% Free</strong> — No catch. Just clarity, direction, and your first step forward.</li>
      </ul>
    </div>

    <!-- RIGHT COLUMN -->
    <div class="right-col">
      <div class="form-box">
        <h3>Download The Free<br>"Designing Your Perfect Reality"<br>Worksheet Now</h3>
        <img src="{{ daniel_url }}" alt="Daniel Lakstins" class="daniel-img">
        <div class="quote-box">
          <div class="quote-label">The 1st Key to Reality Surfing is Clarity</div>
          <p>"Once you write down clearly <strong>'what'</strong> you want to choose in life &amp; then find your <strong>'why,'</strong> the <strong>'how'</strong> &amp; <strong>'when'</strong> will start showing up and manifestations will follow."</p>
          <div class="attribution">— Daniel Lakstins</div>
        </div>

        {% if error %}
        <div class="error-msg">{{ error }}</div>
        {% endif %}

        <form action="/subscribe" method="POST">
          <div class="form-group">
            <label>First Name</label>
            <input type="text" name="first_name" placeholder="Enter your first name" required>
          </div>
          <div class="form-group">
            <label>Email Address</label>
            <input type="email" name="email" placeholder="Enter your best email" required>
          </div>
          <button type="submit" class="cta-btn">&#8595; Get Your Download Now</button>
        </form>
        <p class="privacy-note">🔒 Your privacy is protected. No spam, ever. Unsubscribe anytime.</p>
      </div>
    </div>
  </div>

  <div class="footer">
    &copy; 2026 Ultimate Reality Surfing &bull; Daniel Lakstins &bull;
    <a href="mailto:support@ultimaterealitysurfing.com">support@ultimaterealitysurfing.com</a>
    &bull; <a href="/privacy">Privacy Policy</a>
  </div>
</body>
</html>"""


# ─────────────────────────────────────────────
# THANK YOU PAGE HTML
# ─────────────────────────────────────────────
THANKYOU_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Your Worksheet Is Ready! | Ultimate Reality Surfing</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { font-family: 'Arial', sans-serif; background: #f0f4f8; }
    .header {
      background: linear-gradient(135deg, #1a3a6b 0%, #0d2347 100%);
      padding: 18px 30px;
      text-align: center;
      border-bottom: 4px solid #d4af37;
    }
    .header img.logo { max-height: 75px; max-width: 280px; object-fit: contain; }

    .content {
      max-width: 720px;
      margin: 50px auto;
      padding: 0 20px;
    }

    /* CONFIRMATION BOX */
    .confirm-box {
      background: white;
      border-radius: 12px;
      padding: 40px;
      box-shadow: 0 8px 32px rgba(0,0,0,0.1);
      text-align: center;
      margin-bottom: 30px;
    }
    .checkmark {
      width: 80px;
      height: 80px;
      background: linear-gradient(135deg, #27ae60, #1e8449);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 0 auto 24px;
      font-size: 38px;
      color: white;
      box-shadow: 0 4px 16px rgba(39,174,96,0.4);
    }
    .confirm-box h1 {
      font-size: 30px;
      color: #1a3a6b;
      margin-bottom: 14px;
    }
    .confirm-box p {
      font-size: 16px;
      color: #555;
      line-height: 1.7;
      margin-bottom: 20px;
    }
    .download-btn {
      display: inline-block;
      padding: 18px 44px;
      background: linear-gradient(135deg, #1a3a6b 0%, #0d2347 100%);
      color: white;
      text-decoration: none;
      border-radius: 8px;
      font-size: 18px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 1px;
      box-shadow: 0 4px 14px rgba(26,58,107,0.4);
      transition: transform 0.1s;
    }
    .download-btn:hover { transform: translateY(-2px); }
    .pdf-note {
      font-size: 12px;
      color: #999;
      margin-top: 12px;
    }
    .email-note {
      background: #f0f8ff;
      border: 1px solid #bee3f8;
      border-radius: 8px;
      padding: 14px 20px;
      margin-top: 20px;
      font-size: 14px;
      color: #2c5282;
    }

    /* UPSELL BOX */
    .upsell-box {
      background: white;
      border-radius: 12px;
      box-shadow: 0 8px 32px rgba(0,0,0,0.1);
      overflow: hidden;
      margin-bottom: 30px;
    }
    .upsell-header {
      background: linear-gradient(135deg, #d4af37 0%, #b8960c 100%);
      padding: 20px 30px;
      text-align: center;
    }
    .upsell-header .badge {
      display: inline-block;
      background: #1a3a6b;
      color: white;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 2px;
      padding: 4px 12px;
      border-radius: 20px;
      margin-bottom: 10px;
    }
    .upsell-header h2 {
      color: #1a1a1a;
      font-size: 26px;
      font-weight: 900;
      line-height: 1.2;
    }
    .upsell-header .price-tag {
      color: #1a1a1a;
      font-size: 18px;
      font-weight: 700;
      margin-top: 8px;
    }
    .upsell-header .price-tag span {
      font-size: 32px;
      font-weight: 900;
    }
    .upsell-body { padding: 30px; }
    .upsell-body p {
      font-size: 15px;
      color: #444;
      line-height: 1.75;
      margin-bottom: 16px;
    }
    .upsell-body h3 {
      font-size: 17px;
      color: #1a3a6b;
      margin: 20px 0 12px;
      font-weight: 800;
    }
    .module-list { list-style: none; margin-bottom: 20px; }
    .module-list li {
      padding: 10px 0 10px 32px;
      position: relative;
      font-size: 14px;
      color: #333;
      border-bottom: 1px solid #f0f0f0;
    }
    .module-list li:before {
      content: "▶";
      position: absolute;
      left: 0;
      color: #d4af37;
      font-size: 12px;
      top: 12px;
    }
    .module-list li strong { color: #1a3a6b; }
    .upsell-cta-btn {
      display: block;
      width: 100%;
      padding: 18px;
      background: linear-gradient(135deg, #27ae60 0%, #1e8449 100%);
      color: white;
      text-decoration: none;
      border-radius: 8px;
      font-size: 18px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 1px;
      text-align: center;
      box-shadow: 0 4px 14px rgba(39,174,96,0.4);
      transition: transform 0.1s;
      margin-top: 20px;
    }
    .upsell-cta-btn:hover { transform: translateY(-2px); }
    .upsell-skip {
      text-align: center;
      margin-top: 14px;
      font-size: 12px;
      color: #999;
    }
    .upsell-skip a { color: #999; text-decoration: underline; }

    /* FOOTER */
    .footer {
      background: #1a1a1a;
      color: #666;
      text-align: center;
      padding: 20px;
      font-size: 12px;
      margin-top: 20px;
    }
    .footer a { color: #888; text-decoration: none; }

    @media (max-width: 600px) {
      .confirm-box, .upsell-body { padding: 24px 20px; }
      .confirm-box h1 { font-size: 24px; }
      .upsell-header h2 { font-size: 20px; }
    }
  </style>
</head>
<body>
  <div class="header">
    <img src="{{ logo_url }}" alt="Ultimate Reality Surfing" class="logo">
  </div>

  <div class="content">
    <!-- CONFIRMATION BOX -->
    <div class="confirm-box">
      <div class="checkmark">&#10003;</div>
      <h1>You're In, {{ first_name }}! 🎉</h1>
      <p>
        Your <strong>"Designing Your Perfect Reality"</strong> worksheet is ready.
        Click the button below to download it now — and check your inbox for a
        confirmation email with your download link.
      </p>
      <a href="{{ worksheet_url }}" class="download-btn" target="_blank">
        &#8595;&nbsp; Download Your Worksheet Now
      </a>
      <p class="pdf-note">(PDF opens in a new tab — right-click to save to your device)</p>
      <div class="email-note">
        📧 <strong>Check your inbox!</strong> We've sent you a welcome email from
        <em>support@ultimaterealitysurfing.com</em> — your 30-day Reality Surfing journey
        starts today. Add us to your contacts so you don't miss a single email.
      </div>
    </div>

    <!-- UPSELL BOX -->
    <div class="upsell-box">
      <div class="upsell-header">
        <div class="badge">Special One-Time Offer</div>
        <h2>Ready to Go From Worksheet<br>to Full Transformation?</h2>
        <div class="price-tag">Introducing <strong>Reality Unlocked</strong> — Only <span>$47</span></div>
      </div>
      <div class="upsell-body">
        <p>
          {{ first_name }}, you just took the first step by downloading the worksheet.
          But here's the truth: <strong>most people fill out the worksheet and then go right back
          to their old patterns.</strong> Not because they don't want change — but because
          they don't have the system to make it stick.
        </p>
        <p>
          <strong>Reality Unlocked</strong> is the complete step-by-step video course that gives you
          that system. In just 3 focused modules, you'll discover exactly how to break the
          "Groundhog Day" loop, shift your timeline, and start living the reality you just wrote down
          on that worksheet.
        </p>
        <h3>What You'll Learn in Reality Unlocked:</h3>
        <ul class="module-list">
          <li><strong>Module 1 — The Illusion of the Hamster Wheel:</strong> Why you feel stuck (and the one mindset shift that breaks the cycle forever)</li>
          <li><strong>Module 2 — Shifting Timelines (Transurfing Basics):</strong> The "Space of Variations" concept that explains why wanting something too much pushes it away — and what to do instead</li>
          <li><strong>Module 3 — Practical Application:</strong> The 5-minute morning reality set, how to ignore contradicting 3D reality, and your exact next steps to mastery</li>
        </ul>
        <p>
          This is a fully automated, self-paced course. Watch it on your own schedule.
          No live calls required. Just you, the videos, and your new reality.
        </p>
        <p style="font-size:14px; color:#888;">
          <em>This special $47 offer is only available on this page. Once you leave, it goes back to the regular price.</em>
        </p>
        <a href="{{ reality_unlocked_url }}" class="upsell-cta-btn">
          Yes! I Want Reality Unlocked for $47 →
        </a>
        <div class="upsell-skip">
          <a href="#">No thanks, I'll just use the free worksheet for now</a>
        </div>
      </div>
    </div>
  </div>

  <div class="footer">
    &copy; 2026 Ultimate Reality Surfing &bull; Daniel Lakstins &bull;
    <a href="mailto:support@ultimaterealitysurfing.com">support@ultimaterealitysurfing.com</a>
    &bull; <a href="/privacy">Privacy Policy</a>
  </div>
</body>
</html>"""


# ─────────────────────────────────────────────
# REALITY UNLOCKED SALES PAGE HTML
# ─────────────────────────────────────────────
REALITY_UNLOCKED_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Reality Unlocked — The $47 Course That Changes Everything | Ultimate Reality Surfing</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { font-family: 'Arial', sans-serif; background: #0d0d0d; color: #eee; }

    /* HEADER */
    .header {
      background: linear-gradient(135deg, #1a3a6b 0%, #0d2347 100%);
      padding: 18px 30px;
      text-align: center;
      border-bottom: 4px solid #d4af37;
    }
    .header img.logo { max-height: 75px; max-width: 280px; object-fit: contain; }

    /* HERO */
    .hero {
      background: linear-gradient(160deg, #0d2347 0%, #1a1a1a 100%);
      padding: 70px 20px;
      text-align: center;
      border-bottom: 3px solid #d4af37;
    }
    .hero .eyebrow {
      display: inline-block;
      background: #d4af37;
      color: #1a1a1a;
      font-size: 12px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 3px;
      padding: 6px 18px;
      border-radius: 20px;
      margin-bottom: 24px;
    }
    .hero h1 {
      font-size: 48px;
      font-weight: 900;
      color: #fff;
      line-height: 1.15;
      max-width: 800px;
      margin: 0 auto 20px;
    }
    .hero h1 span { color: #f5d020; }
    .hero .hero-sub {
      font-size: 20px;
      color: #aaa;
      max-width: 620px;
      margin: 0 auto 36px;
      line-height: 1.6;
    }
    .hero-cta-btn {
      display: inline-block;
      padding: 20px 52px;
      background: linear-gradient(135deg, #27ae60 0%, #1e8449 100%);
      color: white;
      text-decoration: none;
      border-radius: 8px;
      font-size: 20px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 1px;
      box-shadow: 0 6px 24px rgba(39,174,96,0.5);
      transition: transform 0.1s;
    }
    .hero-cta-btn:hover { transform: translateY(-3px); }
    .hero-price {
      margin-top: 16px;
      font-size: 15px;
      color: #888;
    }
    .hero-price strong { color: #f5d020; font-size: 22px; }

    /* SECTION WRAPPER */
    .section { max-width: 800px; margin: 0 auto; padding: 60px 20px; }
    .section h2 {
      font-size: 32px;
      font-weight: 900;
      color: #fff;
      margin-bottom: 20px;
      line-height: 1.25;
    }
    .section h2 span { color: #f5d020; }
    .section p {
      font-size: 16px;
      color: #bbb;
      line-height: 1.8;
      margin-bottom: 18px;
    }

    /* PROBLEM SECTION */
    .problem-section { background: #111; border-top: 1px solid #222; border-bottom: 1px solid #222; }
    .problem-section .section p strong { color: #fff; }

    /* MODULE CARDS */
    .modules-section { background: #0d0d0d; }
    .module-card {
      background: #1a1a1a;
      border: 1px solid #333;
      border-left: 5px solid #d4af37;
      border-radius: 8px;
      padding: 24px 28px;
      margin-bottom: 20px;
    }
    .module-card .module-num {
      font-size: 11px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 2px;
      color: #d4af37;
      margin-bottom: 8px;
    }
    .module-card h3 {
      font-size: 20px;
      font-weight: 800;
      color: #fff;
      margin-bottom: 12px;
    }
    .module-card ul { list-style: none; }
    .module-card ul li {
      font-size: 14px;
      color: #aaa;
      padding: 6px 0 6px 22px;
      position: relative;
      border-bottom: 1px solid #2a2a2a;
    }
    .module-card ul li:last-child { border-bottom: none; }
    .module-card ul li:before {
      content: "▶";
      position: absolute;
      left: 0;
      color: #d4af37;
      font-size: 10px;
      top: 8px;
    }

    /* TESTIMONIAL / QUOTE */
    .quote-section { background: #111; border-top: 1px solid #222; border-bottom: 1px solid #222; }
    .big-quote {
      background: linear-gradient(135deg, #1a3a6b 0%, #0d2347 100%);
      border-radius: 12px;
      padding: 36px;
      text-align: center;
    }
    .big-quote p {
      font-size: 20px;
      color: #fff;
      font-style: italic;
      line-height: 1.6;
      margin-bottom: 16px;
    }
    .big-quote .attr { color: #d4af37; font-size: 14px; font-weight: 700; }

    /* PRICING BOX */
    .pricing-section { background: #0d0d0d; }
    .pricing-box {
      background: linear-gradient(160deg, #1a3a6b 0%, #0d2347 100%);
      border: 2px solid #d4af37;
      border-radius: 14px;
      padding: 40px;
      text-align: center;
    }
    .pricing-box .badge {
      display: inline-block;
      background: #d4af37;
      color: #1a1a1a;
      font-size: 11px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 2px;
      padding: 5px 16px;
      border-radius: 20px;
      margin-bottom: 20px;
    }
    .pricing-box h2 {
      font-size: 28px;
      color: #fff;
      margin-bottom: 10px;
    }
    .pricing-box .price {
      font-size: 64px;
      font-weight: 900;
      color: #f5d020;
      line-height: 1;
      margin: 16px 0;
    }
    .pricing-box .price sup { font-size: 30px; vertical-align: top; margin-top: 14px; }
    .pricing-box .price-note {
      font-size: 14px;
      color: #aaa;
      margin-bottom: 24px;
    }
    .includes-list { list-style: none; text-align: left; margin: 20px 0 28px; }
    .includes-list li {
      font-size: 15px;
      color: #ccc;
      padding: 8px 0 8px 28px;
      position: relative;
      border-bottom: 1px solid rgba(255,255,255,0.08);
    }
    .includes-list li:before {
      content: "✓";
      position: absolute;
      left: 0;
      color: #27ae60;
      font-weight: 900;
      font-size: 16px;
    }
    .buy-btn {
      display: block;
      width: 100%;
      padding: 20px;
      background: linear-gradient(135deg, #27ae60 0%, #1e8449 100%);
      color: white;
      text-decoration: none;
      border-radius: 8px;
      font-size: 20px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 1px;
      box-shadow: 0 6px 24px rgba(39,174,96,0.5);
      transition: transform 0.1s;
    }
    .buy-btn:hover { transform: translateY(-2px); }
    .guarantee {
      margin-top: 20px;
      font-size: 13px;
      color: #888;
    }
    .guarantee strong { color: #aaa; }

    /* FOOTER */
    .footer {
      background: #080808;
      color: #444;
      text-align: center;
      padding: 24px;
      font-size: 12px;
      border-top: 1px solid #222;
    }
    .footer a { color: #555; text-decoration: none; }

    @media (max-width: 600px) {
      .hero h1 { font-size: 32px; }
      .hero-cta-btn { padding: 16px 32px; font-size: 16px; }
      .pricing-box .price { font-size: 48px; }
    }
  </style>
</head>
<body>
  <div class="header">
    <img src="{{ logo_url }}" alt="Ultimate Reality Surfing" class="logo">
  </div>

  <!-- HERO -->
  <div class="hero">
    <div class="eyebrow">New Course — Limited Founding Member Price</div>
    <h1>Stop Reacting to Life.<br>Start <span>Designing It.</span></h1>
    <p class="hero-sub">
      The complete beginner's system for breaking the Groundhog Day loop,
      shifting your timeline, and manifesting the reality you actually want —
      in just 3 focused modules.
    </p>
    <a href="#buy" class="hero-cta-btn">Get Instant Access for $47 →</a>
    <p class="hero-price">One-time payment. Lifetime access. <strong>$47</strong></p>
  </div>

  <!-- PROBLEM SECTION -->
  <div class="problem-section">
    <div class="section">
      <h2>Does This Sound <span>Familiar?</span></h2>
      <p>
        You've read the books. You've watched the videos. You've tried the affirmations.
        And yet... <strong>nothing has really changed.</strong> You wake up in the same situation,
        with the same worries, the same patterns, the same feeling that the life you want
        is just slightly out of reach.
      </p>
      <p>
        That's not your fault. The problem isn't your desire or your effort.
        The problem is that <strong>you've been taught to react to reality instead of design it.</strong>
        You've been stuck in what I call the Groundhog Day loop — and most people stay there their entire lives.
      </p>
      <p>
        <strong>Reality Unlocked</strong> is the exit ramp. It's the system I've spent years developing
        — combining the Law of Assumption, Transurfing principles, and practical daily techniques
        into a simple, actionable framework that actually works.
      </p>
    </div>
  </div>

  <!-- MODULES SECTION -->
  <div class="modules-section">
    <div class="section">
      <h2>What You'll Learn in <span>Reality Unlocked</span></h2>
      <p>Three focused modules. Nine powerful lessons. Zero fluff.</p>

      <div class="module-card">
        <div class="module-num">Module 1</div>
        <h3>The Illusion of the Hamster Wheel</h3>
        <ul>
          <li>Why you feel stuck — the Groundhog Day effect explained</li>
          <li>Introduction to Reality Creation vs. Reality Reaction</li>
          <li>The Law of Assumption explained simply (and why it works)</li>
        </ul>
      </div>

      <div class="module-card">
        <div class="module-num">Module 2</div>
        <h3>Shifting Timelines — Transurfing Basics</h3>
        <ul>
          <li>The concept of the "Space of Variations" — your infinite possibilities</li>
          <li>Dropping importance: why wanting it too much pushes it away</li>
          <li>The power of the "Plait" — Intention vs. Desire (this changes everything)</li>
        </ul>
      </div>

      <div class="module-card">
        <div class="module-num">Module 3</div>
        <h3>Practical Application — Your Daily Reality Practice</h3>
        <ul>
          <li>The 5-minute morning reality set (do this every day)</li>
          <li>How to ignore the 3D reality when it contradicts your goal</li>
          <li>Your exact next steps: moving from theory to mastery</li>
        </ul>
      </div>
    </div>
  </div>

  <!-- QUOTE SECTION -->
  <div class="quote-section">
    <div class="section">
      <div class="big-quote">
        <p>"The 1st Key to Reality Surfing is Clarity. Once you write down clearly 'what' you want
        to choose in life and then find your 'why,' the 'how' and 'when' will start showing up
        and manifestations will follow."</p>
        <div class="attr">— Daniel Lakstins, Creator of Ultimate Reality Surfing</div>
      </div>
    </div>
  </div>

  <!-- PRICING SECTION -->
  <div class="pricing-section">
    <div class="section" id="buy">
      <h2>Get <span>Instant Access</span> Today</h2>
      <div class="pricing-box">
        <div class="badge">Founding Member Price</div>
        <h2>Reality Unlocked</h2>
        <div class="price"><sup>$</sup>47</div>
        <p class="price-note">One-time payment &bull; Lifetime access &bull; Instant delivery</p>
        <ul class="includes-list">
          <li>3 complete video modules (9 lessons total)</li>
          <li>3 downloadable PDF worksheets (one per module)</li>
          <li>The 5-minute morning reality set practice guide</li>
          <li>Lifetime access — watch at your own pace, forever</li>
          <li>Access to future updates at no extra charge</li>
        </ul>
        <a href="{{ checkout_url }}" class="buy-btn">
          Yes! Give Me Instant Access for $47 →
        </a>
        <p class="guarantee">
          <strong>30-Day Money-Back Guarantee.</strong> If you go through the course and don't feel
          a genuine shift in how you see and create your reality, just email us and we'll refund
          every penny. No questions asked.
        </p>
      </div>
    </div>
  </div>

  <div class="footer">
    &copy; 2026 Ultimate Reality Surfing &bull; Daniel Lakstins &bull;
    <a href="mailto:support@ultimaterealitysurfing.com">support@ultimaterealitysurfing.com</a>
    &bull; <a href="/privacy">Privacy Policy</a>
  </div>
</body>
</html>"""


# ─────────────────────────────────────────────
# PRIVACY POLICY PAGE
# ─────────────────────────────────────────────
PRIVACY_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Privacy Policy | Ultimate Reality Surfing</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { font-family: Arial, sans-serif; background: #f0f4f8; color: #333; }
    .header {
      background: linear-gradient(135deg, #1a3a6b 0%, #0d2347 100%);
      padding: 18px 30px;
      text-align: center;
      border-bottom: 4px solid #d4af37;
    }
    .header img.logo { max-height: 60px; }
    .content { max-width: 700px; margin: 40px auto; padding: 0 20px 60px; }
    h1 { font-size: 28px; color: #1a3a6b; margin-bottom: 20px; }
    h2 { font-size: 18px; color: #1a3a6b; margin: 24px 0 10px; }
    p { font-size: 14px; line-height: 1.75; margin-bottom: 12px; color: #555; }
    .footer { background: #1a1a1a; color: #666; text-align: center; padding: 20px; font-size: 12px; }
    .footer a { color: #888; }
  </style>
</head>
<body>
  <div class="header">
    <img src="{{ logo_url }}" alt="Ultimate Reality Surfing" class="logo">
  </div>
  <div class="content">
    <h1>Privacy Policy</h1>
    <p>Last updated: April 2026</p>
    <p>Ultimate Reality Surfing ("we," "us," or "our") operates this website. This page informs you of our policies regarding the collection, use, and disclosure of personal information.</p>
    <h2>Information We Collect</h2>
    <p>We collect your name and email address when you opt in to receive our free worksheet or purchase a course. This information is used solely to deliver your requested content and send you related educational emails.</p>
    <h2>How We Use Your Information</h2>
    <p>Your information is used to deliver the worksheet, send the 30-day email course, and occasionally notify you of relevant offers. We never sell your data to third parties.</p>
    <h2>Unsubscribe</h2>
    <p>You may unsubscribe from our emails at any time by clicking the unsubscribe link at the bottom of any email.</p>
    <h2>Contact</h2>
    <p>Questions? Email us at <a href="mailto:support@ultimaterealitysurfing.com">support@ultimaterealitysurfing.com</a></p>
  </div>
  <div class="footer">&copy; 2026 Ultimate Reality Surfing &bull; Daniel Lakstins &bull; <a href="mailto:support@ultimaterealitysurfing.com">support@ultimaterealitysurfing.com</a></div>
</body>
</html>"""


# ─────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────
@app.route("/", methods=["GET"])
def index():
    return render_template_string(
        OPTIN_HTML,
        logo_url=LOGO_URL,
        daniel_url=DANIEL_URL,
        worksheet_preview_url=WORKSHEET_PREVIEW_URL,
        error=None
    )


@app.route("/subscribe", methods=["POST"])
def subscribe():
    first_name = request.form.get("first_name", "").strip()
    email = request.form.get("email", "").strip().lower()

    # Basic validation
    if not first_name or not email or "@" not in email:
        return render_template_string(
            OPTIN_HTML,
            logo_url=LOGO_URL,
            daniel_url=DANIEL_URL,
            worksheet_preview_url=WORKSHEET_PREVIEW_URL,
            error="Please enter a valid name and email address."
        )

    # Add contact to systeme.io via API
    headers = {
        "X-API-Key": SYSTEME_API_KEY,
        "Content-Type": "application/json"
    }
    contact_payload = {
        "email": email,
        "firstName": first_name,
        "fields": [],
        "tags": [{"id": WORKSHEET_TAG_ID}]
    }

    try:
        response = requests.post(
            f"{SYSTEME_API_BASE}/contacts",
            headers=headers,
            json=contact_payload,
            timeout=10
        )
        if response.status_code == 409:
            # Contact already exists — add the tag
            contact_data = response.json()
            contact_id = contact_data.get("id")
            if contact_id:
                requests.post(
                    f"{SYSTEME_API_BASE}/contacts/{contact_id}/tags",
                    headers=headers,
                    json={"tagId": WORKSHEET_TAG_ID},
                    timeout=10
                )
        elif response.status_code not in [200, 201]:
            print(f"Systeme.io API error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"API call failed: {e}")

    return redirect(f"/thank-you?name={first_name}&email={email}")


@app.route("/thank-you", methods=["GET"])
def thank_you():
    first_name = request.args.get("name", "Friend")
    return render_template_string(
        THANKYOU_HTML,
        logo_url=LOGO_URL,
        first_name=first_name,
        worksheet_url=WORKSHEET_PDF_URL,
        reality_unlocked_url=REALITY_UNLOCKED_URL
    )


@app.route("/reality-unlocked", methods=["GET"])
def reality_unlocked():
    # checkout_url will be updated once the systeme.io order form is live
    checkout_url = "https://systeme.io/dashboard/funnels/4857535"  # placeholder
    return render_template_string(
        REALITY_UNLOCKED_HTML,
        logo_url=LOGO_URL,
        checkout_url=checkout_url
    )


@app.route("/privacy", methods=["GET"])
def privacy():
    return render_template_string(PRIVACY_HTML, logo_url=LOGO_URL)


@app.route("/health", methods=["GET"])
def health():
    return {"status": "ok", "service": "URS Opt-in Page"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
