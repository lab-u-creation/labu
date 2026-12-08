<?php
/**
 * Plugin Name: LAB.U Contact — Native CF7 Presentation
 * Description: LAB.Uのお問い合わせデザイン。既存Contact Form 7の送信・迷惑メール対策をそのまま使用します。
 * Version: 1.0.1
 * Requires PHP: 7.4
 */

defined('ABSPATH') || exit;

function labu_contact_native_assets() {
    wp_enqueue_style('labu-contact-native', plugins_url('contact-native.css', __FILE__), array(), '1.0.0');
    wp_enqueue_script('labu-contact-native', plugins_url('contact-native.js', __FILE__), array(), '1.0.1', true);
}

add_action('wp_enqueue_scripts', function () {
    if (is_singular()) {
        $post = get_post();
        if ($post && has_shortcode($post->post_content, 'labu_contact')) {
            labu_contact_native_assets();
        }
    }
});

add_shortcode('labu_contact', function ($attributes) {
    $attributes = shortcode_atts(array('id' => '117'), $attributes, 'labu_contact');
    $form_id = absint($attributes['id']);
    if (!shortcode_exists('contact-form-7') || !class_exists('WPCF7_ContactForm') || !WPCF7_ContactForm::get_instance($form_id)) {
        return '<p>フォームを表示できません。お電話 <a href="tel:0359191170">03-5919-1170</a> でお問い合わせください。</p>';
    }

    labu_contact_native_assets();
    // CF7 owns every submission, validation, spam check and delivery decision.
    // This plugin deliberately has no REST route, mail transport, or submission hook.
    $form = do_shortcode('[contact-form-7 id="' . $form_id . '" html_class="labu-native-form" html_id="labu-native-contact"]');
    ob_start();
    ?>
    <section class="labu-native-contact inquiry-layout" data-labu-cf7-id="<?php echo esc_attr($form_id); ?>" aria-label="お問い合わせフォーム">
      <aside class="inquiry-guide">
        <div class="inquiry-guide-statement">
          <p class="eyebrow">LET’S TALK.</p>
          <h2>いまの悩みを、<br><span>次の一歩に。</span></h2>
          <p>まだ、うまく言葉にできなくても。<br>事業のこと、集客のこと、現場のこと。<br>気になっていることから、お聞かせください。</p>
          <div class="inquiry-guide-rule" aria-hidden="true"><span></span><i></i></div>
          <ul class="inquiry-guide-points"><li>課題を整理するところからご相談いただけます。</li><li>サービスやプランが未定でも大丈夫です。</li><li>内容を確認し、担当者よりご連絡します。</li></ul>
          <span class="inquiry-guide-word" aria-hidden="true">NEXT<br>STARTS<br>HERE.</span>
        </div>
        <div class="inquiry-telephone"><p class="eyebrow">TELEPHONE</p><p class="inquiry-telephone-label">お電話でも、お気軽に。</p><a href="tel:0359191170">03-5919-1170<span aria-hidden="true">↗</span></a><p>受付時間 10:00–19:00（平日）</p></div>
      </aside>
      <div class="inquiry-panel">
        <div class="inquiry-panel-top"><p class="eyebrow">CONTACT FORM</p><span>24時間受付</span></div>
        <?php echo $form; // Trusted CF7-generated markup; escaping would break native controls. ?>
        <section class="inquiry-success" data-labu-native-success hidden aria-labelledby="labu-native-success-title">
          <p class="eyebrow">THANK YOU.</p><h2 id="labu-native-success-title" tabindex="-1">お問い合わせを受け付けました。</h2><p>ご相談いただき、ありがとうございます。<br>内容を確認のうえ、担当者よりご連絡します。</p><a class="btn btn-primary" href="<?php echo esc_url(home_url('/')); ?>">トップページに戻る →</a>
        </section>
      </div>
    </section>
    <?php
    return ob_get_clean();
});
