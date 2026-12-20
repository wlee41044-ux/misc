# 한국어 팬 패치: 한글 글꼴 + 설정 화면 "한국어" 버튼
# 지우면 원래대로: game/korean_patch.rpy(.rpyc), game/NanumGothic-*.ttf, game/tl/korean 폴더

init offset = 5

# 처음 켤 때 한국어로 시작 (설정 > Language 에서 언제든 바꿀 수 있음)
define config.default_language = "korean"

init python:
    # 원래 글꼴(GlowSans)은 그대로 두고, 한글 글자만 나눔고딕으로 그린다.
    def _kp_group(nanum, orig):
        g = FontGroup()
        for a, b in ((0x1100, 0x11FF), (0x3130, 0x318F), (0xA960, 0xA97F), (0xAC00, 0xD7FF)):
            g.add(nanum, a, b)
        g.add(orig, None, None)
        return g
    for _orig, _nanum in (("GlowSans-Regular.otf", "NanumGothic-Regular.ttf"),
                          ("GlowSans-Bold.otf", "NanumGothic-Bold.ttf"),
                          ("GlowSans-ExtraBold.otf", "NanumGothic-ExtraBold.ttf"),
                          ("DejaVuSans.ttf", "NanumGothic-Regular.ttf")):
        config.font_name_map[_orig] = _kp_group(_nanum, _orig)

# 원래 설정 화면과 같고, 언어 목록에 "한국어"만 추가
screen preferences():

    tag menu

    use game_menu(_("Preferences"), scroll="viewport"):

        vbox:

            hbox:
                box_wrap True

                if renpy.variant("pc") or renpy.variant("web"):

                    vbox:
                        style_prefix "radio"
                        label _("Display")
                        textbutton _("Window") action Preference("display", "window")
                        textbutton _("Fullscreen") action Preference("display", "fullscreen")

                vbox:
                    style_prefix "radio"
                    label _("Rollback Side")
                    textbutton _("Disable") action Preference("rollback side", "disable")
                    textbutton _("Left") action Preference("rollback side", "left")
                    textbutton _("Right") action Preference("rollback side", "right")

                vbox:
                    style_prefix "check"
                    label _("Skip")
                    textbutton _("Unseen Text") action Preference("skip", "toggle")
                    textbutton _("After Choices") action Preference("after choices", "toggle")
                    textbutton _("Transitions") action InvertSelected(Preference("transitions", "toggle"))

                ## Additional vboxes of type "radio_pref" or "check_pref" can be
                ## added here, to add additional creator-defined preferences.

            null height (4 * gui.pref_spacing)

            hbox:
                style_prefix "slider"
                box_wrap True

                vbox:

                    label _("Text Speed")

                    bar value Preference("text speed")

                    label _("Auto-Forward Time")

                    bar value Preference("auto-forward time")


                    label _("Language")
                    textbutton "English" action Language(None),SetVariable("config.language",'None')
                    textbutton "简体中文" action Language("simplified_chinese"),SetVariable("config.language",'simplified_chinese')
                    textbutton "日本語" action Language("japanese"),SetVariable("config.language",'japanese')
                    textbutton "한국어" action Language("korean"),SetVariable("config.language",'korean')
                    textbutton "Italiano" action Language("italian"),SetVariable("config.language",'italian')
                    textbutton "Español" action Language("spanish"),SetVariable("config.language",'spanish')
                    textbutton "Russian" action Language("russian"),SetVariable("config.language",'russian')
                    #textbutton "HungarianŐű" action Language("hungarian"),SetVariable("config.language",'hungarian')
                    #textbutton "Việt Nam" action Language("vietnamese"),SetVariable("config.language",'vietnamese')

                vbox:

                    if config.has_music:
                        label _("Music Volume")

                        hbox:
                            bar value Preference("music volume")

                    if config.has_sound:

                        label _("Sound Volume")

                        hbox:
                            bar value Preference("sound volume")

                            if config.sample_sound:
                                textbutton _("Test") action Play("sound", config.sample_sound)


                    if config.has_voice:
                        label _("Voice Volume")

                        hbox:
                            bar value Preference("voice volume")

                            if config.sample_voice:
                                textbutton _("Test") action Play("voice", config.sample_voice)

                    if config.has_music or config.has_sound or config.has_voice:
                        null height gui.pref_spacing

                        textbutton _("Mute All"):
                            action Preference("all mute", "toggle")
                            style "mute_all_button"
