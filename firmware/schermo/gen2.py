# Generatore firmware schermo-casa v2 (tema chiaro, icone MDI, mappa live)
import textwrap
APIKEY="!secret api_key"
P="p1s_SERIALE"
VAC="vacuum.xiaomi_robot_vacuum_x20"
V="xiaomi_robot_vacuum_x20"
class L:
    def __init__(s,c): s.c=c
class R:
    def __init__(s,c): s.c=textwrap.dedent(c).strip("\n")
def q(s): return '"'+s.replace('"','\\"')+'"'
def hx(c): return "0x%06X"%c if isinstance(c,int) else c
def val(v,ind):
    # returns text after "key:" (may start with newline)
    if isinstance(v,L):
        return " !lambda |-\n"+"\n".join(" "*(ind+2)+l for l in textwrap.dedent(v.c).strip("\n").split("\n"))
    if isinstance(v,R):
        return "\n"+"\n".join(" "*(ind+2)+l for l in v.c.split("\n"))
    if isinstance(v,dict):
        return "\n"+"\n".join(" "*(ind+2)+k+":"+val(x,ind+2) for k,x in v.items())
    if isinstance(v,bool): return " "+("true" if v else "false")
    return " "+str(v)
def node(kind,props,children=None,ind=8):
    out=[" "*ind+"- "+kind+":"]
    pi=ind+4
    for k,v in props.items():
        if v is None: continue
        out.append(" "*pi+k+":"+val(v,pi))
    if children:
        out.append(" "*pi+"widgets:")
        for c in children: out.append(c(pi+2) if callable(c) else c)
    return "\n".join(out)
def N(kind,props,children=None):
    return lambda ind: node(kind,props,children,ind)
FLAT=dict(pad_all=0,border_width=0,scrollable=False)
def obj(x=0,y=0,w=None,h=None,ch=None,**kw):
    p=dict(x=x,y=y,width=w,height=h); p.update(FLAT); p.update(kw)
    return N("obj",p,ch)
def card(x,y,w,h,ch,**kw):
    p=dict(bg_color=0xFFFFFF,border_color=0xE5E9F2,border_width=1,radius=20,shadow_width=20,shadow_color=0x1E293B,shadow_opa="12%",shadow_ofs_y=6)
    p.update(kw); return obj(x,y,w,h,ch,**p)
def btn(x,y,w,h,ch,on_click=None,bg=0xFFFFFF,radius=18,**kw):
    p=dict(x=x,y=y,width=w,height=h,bg_color=bg,radius=radius,shadow_width=0,border_width=0,pad_all=0,scrollable=False)
    p.update(kw)
    if on_click: p["on_click"]=R(on_click)
    return N("button",p,ch)
def lab(text,font,color=0x101828,x=0,y=0,id=None,width=None,align=None,lm=None,ta=None,**kw):
    p=dict(id=id,text=q(text) if not isinstance(text,(L,)) else text,text_font=font,text_color=hx(color),x=x,y=y,width=width,align=align,long_mode=lm,text_align=ta); p.update(kw)
    return N("label",p)
def ico(code,size,color,x=0,y=0,id=None,align=None):
    return lab(code,"mdi_%d"%size,color,x,y,id,align=align)
def pagebg(): return dict(bg_color=0xF4F6FB,bg_grad_color=0xE6EBF5,bg_grad_dir="VER")
CP={ # mdi codepoints
"home":"F02DE","bulb":"F0335","music":"F075A","printer":"F042B","vac":"F070D","sunny":"F0599","night":"F0594","cloudy":"F0590","partly":"F0595","rainy":"F0597","pouring":"F0596","snowy":"F0598","fog":"F0591","hail":"F0592","light":"F0593","lrain":"F067E","srain":"F067F","windy":"F059D",
"calendar":"F00ED","therm":"F050F","news":"F09B6","door":"F081C","exit":"F0A48","movie":"F0FCE","play":"F040A","pause":"F03E4","next":"F04AD","prev":"F04AE","vol":"F057E","drop":"F058E","gauge":"F029A","base":"F0F9C","mop":"F0F73","close":"F0156","check":"F012C","power":"F0425","tree":"F0405","tv":"F0502","bed":"F0099","strip":"F1051","lamp":"F095F","group":"F1253","spotify":"F04C7","alert":"F0026","okc":"F0E1F","spool":"F150E","clock":"F0150","wind":"F059D","water":"F058E","newsp":"F0395","hockey":"F0A9B","arrow":"F0054","cube":"F01A7","timer":"F051F"}
def g(name): return "\\U000"+CP[name] if len(CP[name])==5 else "\\U0000"+CP[name]
def G(name): return g(name)
GL=' !#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]_abcdefghijklmnopqrstuvwxyz°·àèéìòùÀÈÉÌÒÙ’«»–…²'
def yq(s): return "'"+s.replace("'","''")+"'"
fonts=[]
def addfont(id,w,size,glyphs=GL):
    fonts.append(f"  - file: \"gfonts://Montserrat@{w}\"\n    id: {id}\n    size: {size}\n    bpp: 4\n    glyphs: {yq(glyphs)}\n")
for id,w,sz in [("t12",500,12),("t13",400,13),("t14",600,14),("t16",600,16),("t18",600,18),("t20",600,20),("t22",600,22),("t24",600,24),("t30",300,30),("t34",300,34),("t42",300,42)]:
    addfont(id,w,sz)
addfont("fclock",200,72,"0123456789:")
addfont("big",200,80,"0123456789.-°")
mdi_names=[n for i,n in enumerate(CP) if CP[n] not in [CP[m] for m in list(CP)[:i]]]
mdi_glyphs=",".join('"\\U000%s"'%CP[n] if len(CP[n])==5 else '"\\U0000%s"'%CP[n] for n in mdi_names)
for sz in (22,24,26,32,40,56,96):
    fonts.append(f"  - file: \"https://cdn.jsdelivr.net/npm/@mdi/font@7.4.47/fonts/materialdesignicons-webfont.ttf\"\n    id: mdi_{sz}\n    size: {sz}\n    bpp: 4\n    glyphs: [{mdi_glyphs}]\n")
def mdi(n): return "\\U000"+CP[n]
def icon_text(n): return mdi(n)
# ---- dati
lights=[("l_lampada","Lampada","light.rgbw2_lampada","bulb"),("l_tv","TV","light.rgbw2_tv","tv"),("l_libreria","Libreria","light.caverna_led_libreria","strip"),("l_letto","Letto Luca","light.luca_led_letto","bed"),("l_scriv","Scrivania Luca","light.luca_led_scrivania","lamp"),("l_albero","Albero","light.twinkly_f72325_albero_black","tree"),("l_entrata","Entrata","light.twinkly_58cc89_entrata","group"),("l_natale","Natale","light.natale","tree")]
rooms=[(1,"Cucina",123,65),(2,"WC",235,165),(3,"Scale -1",217,63),(4,"Pranzo",95,163),(5,"Atrio",203,94),(6,"Salotto",188,162)]
MAPX,MAPY=100,122
o=[]
w=o.append
w(f'''substitutions:
  name: schermo-casa
  friendly_name: Schermo Casa
esphome:
  name: ${{name}}
  friendly_name: ${{friendly_name}}
esp32:
  board: esp32-s3-devkitc-1
  variant: esp32s3
  flash_size: 16MB
  framework:
    type: esp-idf
    sdkconfig_options:
      CONFIG_ESP32S3_DATA_CACHE_64KB: "y"
      CONFIG_ESP32S3_DATA_CACHE_LINE_64B: "y"
      CONFIG_SPIRAM_FETCH_INSTRUCTIONS: "y"
      CONFIG_SPIRAM_RODATA: "y"
psram:
  mode: octal
  speed: 80MHz
logger:
api:
  actions:
    - action: vai_standby
      then:
        - script.execute: aggiorna_foto
        - lvgl.page.show: page_standby
        - light.turn_on:
            id: back
            brightness: !lambda 'return isnan(id(n_luce_stb).state) ? 0.4f : id(n_luce_stb).state/100.0f;'
    - action: prossima_foto
      then:
        - script.execute: aggiorna_foto
        - light.turn_on:
            id: back
            brightness: !lambda 'return isnan(id(n_luce_att).state) ? 1.0f : id(n_luce_att).state/100.0f;'
        - lvgl.page.show: page_standby
        - script.execute: torna_standby
    - action: mostra_pagina
      variables:
        pagina: string
      then:
        - light.turn_on:
            id: back
            brightness: !lambda 'return isnan(id(n_luce_att).state) ? 1.0f : id(n_luce_att).state/100.0f;'
        - if:
            condition:
              lambda: 'return pagina == "casa";'
            then:
              - lvgl.page.show: page_home
        - if:
            condition:
              lambda: 'return pagina == "pulizia";'
            then:
              - lvgl.page.show: page_pul
        - if:
            condition:
              lambda: 'return pagina == "luci";'
            then:
              - lvgl.page.show: page_luci
        - if:
            condition:
              lambda: 'return pagina == "meteo";'
            then:
              - lvgl.page.show: page_meteo
        - if:
            condition:
              lambda: 'return pagina == "3d";'
            then:
              - lvgl.page.show: page_3d
        - if:
            condition:
              lambda: 'return pagina == "musica";'
            then:
              - lvgl.page.show: page_mus
        - if:
            condition:
              lambda: 'return pagina == "evento";'
            then:
              - lvgl.page.show: page_ev
        - if:
            condition:
              lambda: 'return pagina == "temperature";'
            then:
              - lvgl.page.show: page_temp
        - if:
            condition:
              lambda: 'return pagina == "notizie";'
            then:
              - lvgl.page.show: page_news
        - script.execute: torna_standby
  encryption:
    key: !secret api_key
ota:
  - platform: esphome
    password: !secret ota_password
wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password
  power_save_mode: none
http_request:
  timeout: 20s
  verify_ssl: false
json:
globals:
  - id: g_fc
    type: int
    initial_value: '0'
  - id: g_room
    type: int
    initial_value: '0'
  - id: g_tab
    type: int
    initial_value: '0'
time:
  - platform: homeassistant
    id: ha_time
    timezone: Europe/Zurich
    on_time_sync:
      - script.execute: aggiorna_ora
      - script.execute: carica_news
      - script.execute: aggiorna_evento
    on_time:
      - seconds: 0
        then:
          - script.execute: aggiorna_ora
          - script.execute: aggiorna_evento
i2c:
  sda: GPIO19
  scl: GPIO45
spi:
  clk_pin: GPIO48
  mosi_pin: GPIO47
output:
  - platform: ledc
    pin: GPIO38
    id: bl_out
light:
  - platform: monochromatic
    output: bl_out
    id: back
    name: Retroilluminazione
    restore_mode: ALWAYS_ON
display:
  - platform: mipi_rgb
    model: GUITION-4848S040
    id: tft
    update_interval: never
    auto_clear_enabled: false
touchscreen:
  - platform: gt911
    id: touch
    address: 0x14
    transform:
      mirror_x: true
      mirror_y: true
    on_touch:
      - if:
          condition:
            lvgl.page.is_showing: page_standby
          then:
            - lvgl.page.show: page_home
            - script.execute: sblocca
      - light.turn_on:
          id: back
          brightness: !lambda 'return isnan(id(n_luce_att).state) ? 1.0f : id(n_luce_att).state/100.0f;'
online_image:
  - id: foto
    url: http://192.168.x.210:8096/foto.jpg
    format: JPEG
    type: RGB565
    update_interval: never
    on_download_finished:
      - lvgl.image.update:
          id: img_foto
          src: foto
  - id: mappa
    url: http://192.168.x.210:8097/mappa.jpg
    format: JPEG
    type: RGB565
    update_interval: never
    on_download_finished:
      - lvgl.image.update:
          id: img_map
          src: mappa
interval:
  - interval: 1s
    then:
      - lambda: 'id(g_fc)++;'
      - if:
          condition:
            and:
              - lvgl.page.is_showing: page_standby
              - lambda: 'return id(g_fc) >= (isnan(id(n_foto_sec).state) ? 60 : (int) id(n_foto_sec).state);'
          then:
            - script.execute: aggiorna_foto
  - interval: 6s
    then:
      - if:
          condition:
            and:
              - lvgl.page.is_showing: page_pul
              - lambda: 'return id(g_tab)==1;'
          then:
            - component.update: mappa
  - interval: 10min
    then:
      - script.execute: carica_news
script:
  - id: aggiorna_foto
    then:
      - lambda: 'id(g_fc)=0;'
      - online_image.set_url:
          id: foto
          url: !lambda |-
            std::string b = id(ts_cartelle).state;
            std::string u = "http://192.168.x.210:8096/foto.jpg";
            if (b.empty() || b == "unknown" || b == "unavailable") return u;
            std::string e;
            for (char c : b) {{
              if (c == ' ') e += "%20";
              else if (c == '&' || c == '#' || c == '+' || c == '%') continue;
              else e += c;
            }}
            return u + "?base=" + e;
      - component.update: foto
  - id: torna_standby
    mode: restart
    then:
      - delay: 45s
      - if:
          condition:
            and:
              - lvgl.is_idle:
                  timeout: 40s
              - lambda: 'return id(ts_stb_on).state != "off";'
          then:
            - script.execute: aggiorna_foto
            - lvgl.page.show: page_standby
            - light.turn_on:
                id: back
                brightness: !lambda 'return isnan(id(n_luce_stb).state) ? 0.4f : id(n_luce_stb).state/100.0f;'
  - id: sblocca
    mode: restart
    then:
      - lvgl.widget.show: blocker
      - delay: 2s
      - lvgl.widget.hide: blocker
  - id: carica_news
    then:
      - http_request.get:
          url: http://192.168.x.210:8097/news.json
          capture_response: true
          on_response:
            then:
              - lambda: |-
                  json::parse_json(body, [](JsonObject root) -> bool {{
                    const char* t = root["t"] | "";
                    const char* s = root["s"] | "";
                    lv_label_set_text(id(lbl_n_tit), t);
                    lv_label_set_text(id(lbl_n_sub), s);
                    lv_obj_t* LN[5] = {{ id(lbl_nw_0), id(lbl_nw_1), id(lbl_nw_2), id(lbl_nw_3), id(lbl_nw_4) }};
                    lv_obj_t* LS[5] = {{ id(lbl_sp_0), id(lbl_sp_1), id(lbl_sp_2), id(lbl_sp_3), id(lbl_sp_4) }};
                    JsonArray an = root["n"]; JsonArray as = root["sp"];
                    for(int i=0;i<5;i++) {{
                      const char* a = (i < (int)an.size()) ? an[i].as<const char*>() : nullptr;
                      const char* b = (i < (int)as.size()) ? as[i].as<const char*>() : nullptr;
                      lv_label_set_text(LN[i], a ? a : "");
                      lv_label_set_text(LS[i], b ? b : "");
                    }}
                    return true;
                  }});
  - id: aggiorna_evento
    then:
      - lvgl.label.update:
          id: lbl_ev_tit
          text: !lambda |-
            std::string m = id(ts_ev_msg).state; if(m.empty()) return std::string("Nessun evento"); return m;
      - lvgl.label.update:
          id: lbl_ev_sub
          text: !lambda |-
            std::string s = id(ts_ev_start).state; std::string loc = id(ts_ev_loc).state;
            if(s.size()<16) return std::string("");
            std::string r = s.substr(11,5);
            if(!loc.empty()) r += " - " + loc;
            return r;
      - lvgl.label.update:
          id: lbl_ev_cap
          text: !lambda |-
            std::string s = id(ts_ev_start).state; auto now = id(ha_time).now();
            if(s.size()<16 || !now.is_valid()) return std::string("");
            int y,mo,d,h,mi; if(sscanf(s.c_str(),"%d-%d-%d %d:%d",&y,&mo,&d,&h,&mi)!=5) return std::string("");
            struct tm tmv = {{}}; tmv.tm_year=y-1900; tmv.tm_mon=mo-1; tmv.tm_mday=d; tmv.tm_hour=h; tmv.tm_min=mi; tmv.tm_isdst=-1;
            time_t t = mktime(&tmv); long diff = (long)(t - now.timestamp);
            static char b[24];
            if(diff < 0) return std::string("adesso");
            long mins = diff/60;
            if(mins < 60) {{ snprintf(b,sizeof(b),"tra %ld min",mins); return std::string(b); }}
            if(mins < 24*60) {{ snprintf(b,sizeof(b),"tra %ldh %02ld",mins/60,mins%60); return std::string(b); }}
            snprintf(b,sizeof(b),"%02d.%02d",d,mo); return std::string(b);
      - lvgl.label.update:
          id: lbl_ev2_tit
          text: !lambda |-
            std::string m = id(ts_ev_msg).state; if(m.empty()) return std::string("Nessun evento in programma"); return m;
      - lvgl.label.update:
          id: lbl_ev2_sub
          text: !lambda |-
            std::string s = id(ts_ev_start).state; std::string loc = id(ts_ev_loc).state;
            if(s.size()<16) return std::string("");
            std::string r = s.substr(8,2) + "." + s.substr(5,2) + "." + s.substr(0,4) + " alle " + s.substr(11,5);
            if(!loc.empty()) r += "\\n" + loc;
            return r;
  - id: aggiorna_ora
    then:
      - lvgl.label.update:
          id: lbl_sb_ora
          text: !lambda |-
            auto t=id(ha_time).now(); if(!t.is_valid()) return "--:--";
            static char b[8]; snprintf(b,sizeof(b),"%02d:%02d",t.hour,t.minute); return b;
      - lvgl.label.update:
          id: lbl_home_ora
          text: !lambda |-
            auto t=id(ha_time).now(); if(!t.is_valid()) return "--:--";
            static char b[8]; snprintf(b,sizeof(b),"%02d:%02d",t.hour,t.minute); return b;
      - lvgl.label.update:
          id: lbl_sb_data
          text: !lambda |-
            auto t=id(ha_time).now(); if(!t.is_valid()) return "";
            static const char* gg[]={{"Domenica","Lunedi","Martedi","Mercoledi","Giovedi","Venerdi","Sabato"}};
            static const char* mm[]={{"gennaio","febbraio","marzo","aprile","maggio","giugno","luglio","agosto","settembre","ottobre","novembre","dicembre"}};
            static char b[48]; snprintf(b,sizeof(b),"%s %d %s",gg[t.day_of_week-1],t.day_of_month,mm[t.month-1]); return b;
      - lvgl.label.update:
          id: lbl_home_data
          text: !lambda |-
            auto t=id(ha_time).now(); if(!t.is_valid()) return "";
            static const char* gg[]={{"DOMENICA","LUNEDI","MARTEDI","MERCOLEDI","GIOVEDI","VENERDI","SABATO"}};
            static const char* mm[]={{"GENNAIO","FEBBRAIO","MARZO","APRILE","MAGGIO","GIUGNO","LUGLIO","AGOSTO","SETTEMBRE","OTTOBRE","NOVEMBRE","DICEMBRE"}};
            static char b[48]; snprintf(b,sizeof(b),"%s %d %s",gg[t.day_of_week-1],t.day_of_month,mm[t.month-1]); return b;
''')
w("font:\n"+"".join(fonts))
# ---------- sensori
def hs(id,ent,fmt,labels,attr=None,extra=""):
    a=f"\n    attribute: {attr}" if attr else ""
    ups="".join(f'''      - lvgl.label.update:
          id: {l}
          text: !lambda |-
            if(isnan(x)) return std::string("--"); static char b[40]; snprintf(b,sizeof(b),"{fmt}",x); return std::string(b);
''' for l in labels)
    return f'''  - platform: homeassistant
    id: {id}
    entity_id: {ent}{a}
    on_value:
{ups}{extra}'''
S=[]
S.append(hs("s_temp","sensor.meteoswiss_at_0000_otl_temperature_at_0000","%.1f\\u00b0",["lbl_h_temp","lbl_m_temp"]))
S.append(hs("s_umid","sensor.meteoswiss_at_0000_otl_relative_humidity_at_0000","%.0f%%",["lbl_m_umid"]))
S.append(hs("s_vento","sensor.meteoswiss_at_0000_otl_wind_speed_at_0000","%.0f km/h",["lbl_m_vento"]))
S.append(hs("s_press","sensor.meteoswiss_at_0000_otl_air_pressure_at_0000","%.0f",["lbl_m_press"]))
S.append(hs("s_salotto","sensor.timmerflotte_temp_hmd_sensor_temperatura","%.1f\\u00b0 Salotto",["lbl_t_tit"]))
S.append(hs("s_caverna","sensor.sensore_temperatura_esempio_temperature_p_2_1","Caverna %.1f\\u00b0",["lbl_t_sub"]))
S.append(hs("s_salotto2","sensor.timmerflotte_temp_hmd_sensor_temperatura","%.1f\\u00b0",["lbl_t2_sal"]))
S.append(hs("s_caverna2","sensor.sensore_temperatura_esempio_temperature_p_2_1","%.1f\\u00b0",["lbl_t2_cav"]))
S.append(hs("s_bat",f"sensor.{V}_battery_level","%.0f%%",["lbl_r_bat","lbl_pu_bat"],extra='''      - lvgl.arc.update:
          id: arc_bat
          value: !lambda 'return isnan(x) ? 0 : (int)x;'
'''))
S.append(hs("s_area",f"sensor.{V}_cleaned_area","%.0f m2",["lbl_pu_area"]))
S.append(hs("s_ctime",f"sensor.{V}_cleaning_time","%.0f min",["lbl_pu_time"]))
S.append(hs("s_ccount",f"sensor.{V}_cleaning_count","%.0f pulizie totali",["lbl_pu_cnt"]))
for k,ent,lab_ in (("brush","main_brush_left","lbl_mn_1"),("side","side_brush_left","lbl_mn_2"),("filter","filter_left","lbl_mn_3"),("mop","mop_pad_left","lbl_mn_4")):
    n={"brush":1,"side":2,"filter":3,"mop":4}[k]
    S.append(hs(f"s_mn{n}",f"sensor.{V}_{ent}","%.0f%%",[lab_],extra=f'''      - lvgl.bar.update:
          id: bar_mn{n}
          value: !lambda 'return isnan(x) ? 0 : (int)x;'
'''))
S.append(hs("s_prog",f"sensor.{P}_print_progress","%.0f%%",["lbl_p_prog"],extra='''      - lvgl.arc.update:
          id: arc_prog
          value: !lambda 'return isnan(x) ? 0 : (int)x;'
'''))
S.append(hs("s_noz",f"sensor.{P}_nozzle_temperature","%.0f\\u00b0",["lbl_p_noz"]))
S.append(hs("s_bed",f"sensor.{P}_bed_temperature","%.0f\\u00b0",["lbl_p_bed"]))
S.append('''  - platform: homeassistant
    id: s_rem
    entity_id: sensor.%s_remaining_time
    on_value:
      - lvgl.label.update:
          id: lbl_p_rem
          text: !lambda |-
            if(isnan(x)) return std::string("--"); int m=(int)x; static char b[24]; snprintf(b,sizeof(b),"%%dh %%02dm",m/60,m%%60); return std::string(b);
''' % P)
S.append(hs("s_tot","sensor.locale_filamento_totale","%.0f g",["lbl_p_tot"]))
cols=[0xEF4444,0x3B82F6,0xEAB308,0x22C55E]
for i in range(1,5):
    S.append(hs(f"s_t{i}",f"sensor.{P}_ams_1_tray_{i}",f"%.0f%%",[f"lbl_p_t{i}"],attr="remain",extra=f'''      - lvgl.bar.update:
          id: bar_t{i}
          value: !lambda 'return isnan(x) ? 0 : (int)x;'
'''))
S.append('''  - platform: homeassistant
    id: s_vol
    entity_id: media_player.denon_avr_x2600h
    attribute: volume_level
    on_value:
      - lvgl.label.update:
          id: lbl_med_vol
          text: !lambda |-
            if(isnan(x)) return std::string("--"); static char b[16]; snprintf(b,sizeof(b),"%.0f",x*100); return std::string(b);
      - lvgl.slider.update:
          id: sl_vol
          value: !lambda 'return isnan(x) ? 0 : (int)(x*100);'
''')
S.append('''  - platform: homeassistant\n    id: n_luce_att\n    entity_id: input_number.schermo_luce_attiva\n    internal: true\n''')
S.append('''  - platform: homeassistant\n    id: n_luce_stb\n    entity_id: input_number.schermo_luce_standby\n    internal: true\n''')
S.append('''  - platform: homeassistant\n    id: n_stb_sec\n    entity_id: input_number.schermo_standby_secondi\n    internal: true\n''')
S.append('''  - platform: homeassistant\n    id: n_foto_sec\n    entity_id: input_number.schermo_foto_secondi\n    internal: true\n''')
w("sensor:\n"+"".join(S))
def icon_cond(var):
    m={"sunny":("Soleggiato","sunny"),"clear-night":("Sereno","night"),"cloudy":("Nuvoloso","cloudy"),"partlycloudy":("Parz. nuvoloso","partly"),"rainy":("Pioggia","rainy"),"pouring":("Pioggia forte","pouring"),"snowy":("Neve","snowy"),"snowy-rainy":("Nevischio","srain"),"fog":("Nebbia","fog"),"hail":("Grandine","hail"),"lightning":("Temporale","light"),"lightning-rainy":("Temporale","lrain"),"windy":("Ventoso","windy"),"windy-variant":("Ventoso","windy"),"exceptional":("Eccezionale","alert")}
    c1="".join(f'if({var}=="{k}") return std::string("{v[0]}");\n            ' for k,v in m.items())
    c2="".join(f'if({var}=="{k}") return std::string("{mdi(v[1])}");\n            ' for k,v in m.items())
    return c1,c2
c1,c2=icon_cond("x")
c1h,_=icon_cond("x")
rs={"docked":"In base","cleaning":"Sta pulendo","returning":"Torna alla base","paused":"In pausa","idle":"Fermo","error":"Errore"}
rsl="".join(f'if(x=="{k}") return std::string("{v}");\n            ' for k,v in rs.items())
w(f'''text_sensor:
  - platform: homeassistant
    id: ts_stb_on
    entity_id: input_boolean.schermo_standby
    internal: true
  - platform: homeassistant
    id: ts_cartelle
    entity_id: input_text.schermo_foto_cartelle
    internal: true
  - platform: homeassistant
    id: ts_meteo
    entity_id: weather.meteoswiss_at_0000_otl_weather_at_0000
    on_value:
      - lvgl.label.update:
          id: lbl_m_cond
          text: !lambda |-
            {c1}return x;
      - lvgl.label.update:
          id: lbl_h_cond
          text: !lambda |-
            {c1}return x;
      - lvgl.label.update:
          id: lbl_m_icon
          text: !lambda |-
            {c2}return std::string("{mdi('partly')}");
      - lvgl.label.update:
          id: lbl_h_icon
          text: !lambda |-
            {c2}return std::string("{mdi('partly')}");
  - platform: homeassistant
    id: ts_allerta
    entity_id: sensor.meteoswiss_at_0000_otl_most_severe_weather_warning_at_0000
    on_value:
      - lvgl.label.update:
          id: lbl_m_all
          text: !lambda |-
            if(x=="none" || x=="unknown" || x.empty()) return std::string("Nessuna allerta meteo");
            return std::string("Allerta: ")+x;
  - platform: homeassistant
    id: ts_ev_msg
    entity_id: calendar.principale
    attribute: message
    on_value:
      - script.execute: aggiorna_evento
  - platform: homeassistant
    id: ts_ev_start
    entity_id: calendar.principale
    attribute: start_time
    on_value:
      - script.execute: aggiorna_evento
  - platform: homeassistant
    id: ts_ev_loc
    entity_id: calendar.principale
    attribute: location
    on_value:
      - script.execute: aggiorna_evento
  - platform: homeassistant
    id: ts_vac
    entity_id: {VAC}
    on_value:
      - lvgl.label.update:
          id: lbl_r_stato
          text: !lambda |-
            {rsl}return x;
      - lvgl.label.update:
          id: lbl_pu_stato
          text: !lambda |-
            {rsl}return x;
  - platform: homeassistant
    id: ts_room
    entity_id: sensor.{V}_current_room
    on_value:
      - lvgl.label.update:
          id: lbl_pu_room
          text: !lambda |-
            return std::string("Stanza: ")+x;
''')
for i,nm,_,_ in rooms:
    w(f'''      - if:
          condition:
            lambda: 'return x == "{nm}";'
          then:
            - lvgl.widget.show: dot_{i}
          else:
            - lvgl.widget.hide: dot_{i}
''')
w(f'''  - platform: homeassistant
    id: ts_task
    entity_id: sensor.{P}_task_name
    on_value:
      - lvgl.label.update:
          id: lbl_p_task
          text: !lambda |-
            return x;
  - platform: homeassistant
    id: ts_titolo
    entity_id: media_player.spotify_utente
    attribute: media_title
    on_value:
      - lvgl.label.update:
          id: lbl_med_tit
          text: !lambda |-
            return x;
  - platform: homeassistant
    id: ts_artista
    entity_id: media_player.spotify_utente
    attribute: media_artist
    on_value:
      - lvgl.label.update:
          id: lbl_med_art
          text: !lambda |-
            return x;
  - platform: homeassistant
    id: ts_spot
    entity_id: media_player.spotify_utente
    on_value:
      - lvgl.label.update:
          id: lbl_med_play
          text: !lambda |-
            if(x=="playing") return std::string("{mdi('pause')}"); return std::string("{mdi('play')}");
''')
w("binary_sensor:\n")
for id_,nm,ent,ic in lights:
    w(f'''  - platform: homeassistant
    id: b_{id_}
    entity_id: {ent}
    on_state:
      - lvgl.widget.update:
          id: {id_}
          state:
            checked: !lambda 'return x;'
      - lvgl.label.update:
          id: sub_{id_}
          text: !lambda 'return std::string(x ? "Accesa" : "Spenta");'
      - lvgl.label.update:
          id: ic_{id_}
          text_color: !lambda 'return x ? lv_color_hex(0xD19A00) : lv_color_hex(0x8793A8);'
''')
w(f'''  - platform: homeassistant
    id: b_online
    entity_id: binary_sensor.{P}_online
    on_state:
      - lvgl.label.update:
          id: lbl_p_stato
          text: !lambda 'return std::string(x ? "Stampante accesa" : "Stampante spenta");'
''')
# ---------- LVGL
GRAY=0x667085; DARK=0x101828
NAV=[("nav_home","home","Home","page_home"),("nav_pul","vac","Pulizia","page_pul"),("nav_luci","bulb","Luci","page_luci"),("nav_met","partly","Meteo","page_meteo"),("nav_3d","printer","3D","page_3d"),("nav_mus","music","Musica","page_mus")]
def navset(cur):
    return "\n".join(f"- lvgl.widget.update:\n    id: {i}\n    state:\n      checked: {'true' if i==cur else 'false'}" for i,_,_,_ in NAV)
def hact(service,data):
    s=f"- homeassistant.action:\n    action: {service}\n    data:\n"
    for k,v in data.items(): s+=f"      {k}: {v}\n"
    return s.rstrip("\n")
def vac(service): return hact("vacuum."+service,{"entity_id":VAC})
nav_btns=[]
for k,(i,ic,t,pg) in enumerate(NAV):
    nav_btns.append(btn(11+k*77,6,72,54,[lab(mdi(ic),"mdi_26",None,align="top_mid",y=2),lab(t,"t12",None,align="bottom_mid",y=-2)],on_click=f"- lvgl.page.show: {pg}",radius=14,id=i,bg_opa="TRANSP",text_color=hx(GRAY),checked=dict(bg_opa="COVER",bg_color=DARK,text_color=0xFFFFFF)))
blocker=obj(0,0,480,480,None,id="blocker",bg_opa="TRANSP",hidden=True,clickable=True)
navbar=obj(0,414,480,66,nav_btns,id="navbar",bg_color=0xFFFFFF,bg_opa="94%",radius=0)

def page(id,cur,children,extra_load=""):
    p=dict(pagebg())
    on="\n".join(x for x in [navset(cur) if cur else "", "- lvgl.widget.show: navbar" if cur else "- lvgl.widget.hide: navbar", extra_load] if x)
    out=[f"    - id: {id}"]
    for k,v in p.items(): out.append(f"      {k}:"+val(v,6))
    out.append("      on_load:"+val(R(on),6))
    out.append("      widgets:")
    for c in children: out.append(c(8))
    return "\n".join(out)
def header(t,right=None):
    r=[lab(t,"t24",DARK,x=20,y=18)]
    if right: r.append(right)
    return r
PAS=dict(home=(0xFFF3C4,0xB88A00),blue=(0xDCEBFF,0x2F6FDB),green=(0xDDF5E4,0x1E9E52),purple=(0xEADFFB,0x7A4DD8))
def tile(x,y,kind,icon,cap,ch,on_click=None,capid=None):
    bg,fg=PAS[kind]
    inner=[obj(14,12,36,36,[lab(mdi(icon),"mdi_22",fg,align="center")],bg_color=0xFFFFFF,bg_opa="70%",radius=18),
           lab(cap,"t12",GRAY,x=58,y=22,id=capid)]+ch
    if on_click: return btn(x,y,218,120,inner,on_click=on_click,bg=bg,radius=22)
    return obj(x,y,218,120,inner,bg_color=bg,radius=22)
# ----- Home
home=[
 lab("", "t14", GRAY, x=24,y=14,id="lbl_home_data"),
 lab("--:--","fclock",DARK,x=18,y=30,id="lbl_home_ora"),
 lab(mdi("partly"),"mdi_56","0xF59E0B",x=330,y=26,id="lbl_h_icon"),
 lab("--","t34",DARK,x=392,y=36,id="lbl_h_temp"),
 lab("Città","t14",GRAY,x=24,y=128,id="lbl_h_cond"),
 tile(14,158,"home","calendar","Prossimo evento",[
   lab("Nessun evento","t18",DARK,x=16,y=56,id="lbl_ev_tit",width=190,lm="DOT"),
   lab("","t13",GRAY,x=16,y=84,id="lbl_ev_sub",width=190,lm="DOT")],capid="lbl_ev_cap",on_click="- lvgl.page.show: page_ev"),
 tile(248,158,"blue","therm","In casa",[
   lab("--","t22",DARK,x=16,y=56,id="lbl_t_tit"),
   lab("--","t14",GRAY,x=16,y=88,id="lbl_t_sub")],on_click="- lvgl.page.show: page_temp"),
 tile(14,286,"green","news","Notizie Ticino",[
   lab("--","t14",DARK,x=16,y=52,id="lbl_n_tit",width=190,height=52,lm="DOT"),
   lab("","t12",GRAY,x=16,y=100,id="lbl_n_sub",width=190,lm="DOT")],on_click="- lvgl.page.show: page_news"),
 tile(248,286,"purple","vac","Aspirapolvere",[
   lab("--","t18",DARK,x=16,y=56,id="lbl_r_stato"),
   lab("--","t14",GRAY,x=16,y=86,id="lbl_r_bat")],on_click="- lvgl.page.show: page_pul"),
]
# ----- Pulizia
def tabbtn(id,x,t,show,hide,tab,extra=""):
    oc=f"""- lvgl.widget.show: {show}
- lvgl.widget.hide: {hide}
- globals.set:
    id: g_tab
    value: '{tab}'
- lvgl.widget.update:
    id: {id}
    state:
      checked: true
- lvgl.widget.update:
    id: {'tab_map' if id=='tab_info' else 'tab_info'}
    state:
      checked: false{extra}"""
    p=dict(state=dict(checked=True)) if id=="tab_info" else {}
    return btn(x,4,222,30,[lab(t,"t14",None,align="center")],on_click=oc,radius=15,id=id,bg_opa="TRANSP",text_color=hx(GRAY),checked=dict(bg_opa="COVER",bg_color=DARK,text_color=0xFFFFFF),**p)
tabs=obj(14,78,452,38,[tabbtn("tab_info",4,"Info","cont_info","cont_map",0),tabbtn("tab_map",226,"Mappa","cont_map","cont_info",1,"\n- component.update: mappa")],bg_color=0xE3E8F2,radius=19)
def barw(id,x,y,w,col):
    return N("bar",dict(id=id,x=x,y=y,width=w,height=10,min_value=0,max_value=100,value=0,bg_color=0xE3E8F2,radius=5,indicator=dict(bg_color=col,radius=5)))
mnames=["Spazzola principale","Spazzola laterale","Filtro","Panno mocio"]
info_rows=[lab(mnames[i],"t13",DARK,x=16,y=12+i*31) for i in range(4)]
for i in range(4):
    info_rows.append(barw(f"bar_mn{i+1}",190,17+i*31,200,0x3B82F6))
    info_rows.append(lab("--","t13",GRAY,x=404,y=12+i*31,id=f"lbl_mn_{i+1}",width=34,ta="RIGHT"))
cont_info=obj(0,126,480,288,[
 card(14,0,452,130,[
   N("arc",dict(id="arc_bat",x=14,y=14,width=100,height=100,min_value=0,max_value=100,value=0,rotation=270,start_angle=0,end_angle=360,adjustable=False,arc_color=0xE3E8F2,arc_width=10,indicator=dict(arc_color=0x22C55E,arc_width=10),knob=dict(bg_opa="TRANSP",pad_all=0))),
   lab("--","t22",DARK,id="lbl_pu_bat",x=0,y=0,width=100,ta="CENTER",align="top_left",**{}) if False else lab("--","t22",DARK,id="lbl_pu_bat",x=14,y=52,width=100,ta="CENTER"),
   lab("Ultima pulizia","t12",GRAY,x=140,y=16),
   lab("--","t24",DARK,x=140,y=36,id="lbl_pu_area"),
   lab("--","t16",DARK,x=140,y=70,id="lbl_pu_time"),
   lab("--","t13",GRAY,x=140,y=98,id="lbl_pu_cnt")]),
 card(14,142,452,142,info_rows)],id="cont_info",bg_opa="TRANSP",clickable=False)
chips=[];dots=[]
for i,nm,cx,cy in rooms:
    w_=len(nm)*7+16
    chips.append(btn(MAPX+cx-w_//2,MAPY+cy-11,w_,22,[lab(nm,"t12",None,align="center")],radius=11,bg=0xFFFFFF,bg_opa="92%",text_color=hx(DARK),shadow_width=8,shadow_color=0x1E293B,shadow_opa="25%",
       on_click=f"""- globals.set:
    id: g_room
    value: '{i}'
- lvgl.label.update:
    id: lbl_popup_room
    text: "{nm}"
- lvgl.widget.show: popup"""))
    dots.append(obj(MAPX+cx-7,MAPY+cy-28,14,14,None,id=f"dot_{i}",bg_color=0x22C55E,border_width=2,border_color=0xFFFFFF,radius=7,hidden=True,clickable=False))
def sidebtn(y,ic,act,bg=0xFFFFFF,col=DARK):
    return btn(404,y,56,56,[lab(mdi(ic),"mdi_26",col,align="center")],on_click=act,bg=bg,radius=28,shadow_width=14,shadow_color=0x1E293B,shadow_opa="18%")
cont_map=obj(0,0,480,414,[
 lab("Stanza: --","t13",DARK,x=14,y=134,id="lbl_pu_room",width=84,lm="WRAP"),
 lab("Tocca una stanza per pulire","t12",GRAY,x=14,y=190,width=84,lm="WRAP"),
 N("image",dict(id="img_map",src="mappa",x=MAPX,y=MAPY,clickable=False)),
]+chips+dots+[
 sidebtn(140,"pause",vac("pause")),
 sidebtn(210,"base",vac("return_to_base")),
 sidebtn(280,"play",vac("start"),bg=0x22C55E,col=0xFFFFFF)],id="cont_map",bg_opa="TRANSP",hidden=True,clickable=False)
def segact(mode):
    return f"""- homeassistant.action:
    action: select.select_option
    data:
      entity_id: select.{V}_cleaning_mode
      option: {mode}
- delay: 700ms
- homeassistant.action:
    action: dreame_vacuum.vacuum_clean_segment
    data:
      entity_id: {VAC}
    data_template:
      segments: !lambda 'return std::string("{{{{ ")+to_string(id(g_room))+" }}}}";'
- lvgl.widget.hide: popup"""
def pbtn(x,y,t,ic,act,bg=0xF1F4FA,col=DARK):
    return btn(x,y,185,62,[lab(mdi(ic),"mdi_26",col,x=16,align="left_mid"),lab(t,"t16",col,x=56,align="left_mid")],on_click=act,bg=bg,radius=18)
popup=obj(0,0,480,414,[card(30,110,420,250,[
  lab("Salotto","t24",DARK,x=24,y=18,id="lbl_popup_room"),
  lab("Cosa vuoi fare?","t13",GRAY,x=24,y=52),
  pbtn(20,90,"Aspira","vac",segact("sweeping")),
  pbtn(215,90,"Lava","drop",segact("mopping")),
  pbtn(20,164,"Aspira e lava","mop",segact("sweeping_and_mopping")),
  pbtn(215,164,"Annulla","close","- lvgl.widget.hide: popup",bg=0xFDE8E8,col=0xC0392B)],radius=24)],
  id="popup",bg_color=0x000000,bg_opa="55%",radius=0,hidden=True)
pul=[*header("Pulizia",lab("--","t14",GRAY,id="lbl_pu_stato",x=300,y=24,width=160,ta="RIGHT")),tabs,cont_info,cont_map,popup]
# ----- Luci
ltiles=[]
for k,(id_,nm,ent,ic) in enumerate(lights):
    x=14+(k%2)*234; y=88+(k//2)*78
    ltiles.append(btn(x,y,218,68,[lab(mdi(ic),"mdi_26",0x8793A8,x=16,y=19,id=f"ic_{id_}"),lab(nm,"t16",DARK,x=62,y=12,width=146,lm="DOT"),lab("--","t13",GRAY,x=62,y=38,id=f"sub_{id_}")],
        on_click=hact("light.toggle",{"entity_id":ent}),id=id_,bg=0xFFFFFF,radius=20,shadow_width=14,shadow_color=0x1E293B,shadow_opa="12%",
        checked=dict(bg_color=0xFFE08A,bg_grad_color=0xFFC24B,bg_grad_dir="VER")))
allent=",".join(e for _,_,e,_ in lights)
luci=[*header("Luci"),btn(316,22,150,40,[lab("Spegni tutte","t14",DARK,align="center")],on_click=hact("light.turn_off",{"entity_id":allent}),bg=0xE3E8F2,radius=20),*ltiles]
# ----- Meteo
def mcard(x,ic,cap,vid,suf):
    return card(x,206,144,104,[lab(mdi(ic),"mdi_24",0x2F6FDB,x=16,y=12),lab("--","t22",DARK,x=16,y=46,id=vid),lab(cap,"t12",GRAY,x=16,y=78)])
meteo=[*header("Meteo · Città"),
 lab(mdi("partly"),"mdi_96",0xF59E0B,x=26,y=64,id="lbl_m_icon"),
 lab("--","big",DARK,x=150,y=62,id="lbl_m_temp"),
 lab("--","t20",GRAY,x=152,y=164,id="lbl_m_cond"),
 mcard(14,"drop","Umidità","lbl_m_umid",""),mcard(168,"wind","Vento","lbl_m_vento",""),mcard(322,"gauge","Pressione hPa","lbl_m_press",""),
 card(14,322,452,64,[lab(mdi("alert"),"mdi_26",0xD19A00,x=18,y=18),lab("Nessuna allerta meteo","t16",DARK,x=62,y=20,id="lbl_m_all",width=380,lm="DOT")])]
# ----- 3D
def chip(y,cap,vid):
    return card(226,y,240,52,[lab(cap,"t12",GRAY,x=16,y=5),lab("--","t20",DARK,x=16,y=22,id=vid)],radius=16)
cols=[0xEF4444,0x3B82F6,0xEAB308,0x22C55E]
spool=[]
for i in range(4):
    y=298+i*26
    spool+= [lab(f"Bobina {i+1}","t12",GRAY,x=20,y=y),barw(f"bar_t{i+1}",110,y+3,290,cols[i]),lab("--","t12",DARK,x=414,y=y,id=f"lbl_p_t{i+1}",width=40,ta="RIGHT")]
p3d=[*header("Stampante 3D",lab("--","t13",GRAY,id="lbl_p_stato",x=280,y=26,width=180,ta="RIGHT")),
 N("arc",dict(id="arc_prog",x=18,y=82,width=180,height=180,min_value=0,max_value=100,value=0,rotation=270,start_angle=0,end_angle=360,adjustable=False,arc_color=0xE3E8F2,arc_width=16,indicator=dict(arc_color=0x3B82F6,arc_width=16),knob=dict(bg_opa="TRANSP",pad_all=0))),
 lab("--","t30",DARK,x=18,y=156,width=180,ta="CENTER",id="lbl_p_prog"),
 lab("","t12",GRAY,x=18,y=266,width=180,ta="CENTER",lm="DOT",id="lbl_p_task"),
 chip(88,"Tempo rimasto","lbl_p_rem"),chip(148,"Ugello","lbl_p_noz"),chip(208,"Piano","lbl_p_bed"),
 lab("Filamento a magazzino","t12",GRAY,x=226,y=270),lab("--","t12",DARK,x=400,y=270,width=66,ta="RIGHT",id="lbl_p_tot"),*spool]
# ----- Musica
med=[*header("Musica"),
 card(14,66,452,108,[lab(mdi("spotify"),"mdi_40",0x1DB954,x=18,y=34),lab("--","t20",DARK,x=78,y=26,id="lbl_med_tit",width=360,lm="DOT"),lab("","t14",GRAY,x=78,y=58,id="lbl_med_art",width=360,lm="DOT")]),
 btn(60,196,76,76,[lab(mdi("prev"),"mdi_32",DARK,align="center")],on_click=hact("media_player.media_previous_track",{"entity_id":"media_player.spotify_utente"}),radius=38,shadow_width=14,shadow_color=0x1E293B,shadow_opa="15%"),
 btn(186,184,108,108,[lab(mdi("play"),"mdi_40",0xFFFFFF,align="center",id="lbl_med_play")],on_click=hact("media_player.media_play_pause",{"entity_id":"media_player.spotify_utente"}),bg=DARK,radius=54,shadow_width=18,shadow_color=0x1E293B,shadow_opa="30%"),
 btn(344,196,76,76,[lab(mdi("next"),"mdi_32",DARK,align="center")],on_click=hact("media_player.media_next_track",{"entity_id":"media_player.spotify_utente"}),radius=38,shadow_width=14,shadow_color=0x1E293B,shadow_opa="15%"),
 card(14,310,452,84,[lab(mdi("vol"),"mdi_26",GRAY,x=18,y=28),
   N("slider",dict(id="sl_vol",x=64,y=36,width=300,height=10,min_value=0,max_value=100,value=0,bg_color=0xE3E8F2,indicator=dict(bg_color=DARK),knob=dict(bg_color=0xFFFFFF,border_color=DARK,border_width=3,pad_all=6),
     on_release=R('''- homeassistant.action:
    action: media_player.volume_set
    data:
      entity_id: media_player.denon_avr_x2600h
      volume_level: !lambda 'return str_sprintf("%.2f", lv_slider_get_value(id(sl_vol))/100.0f);'
'''))),
   lab("--","t20",DARK,x=380,y=24,id="lbl_med_vol",width=56,ta="RIGHT"),lab("Denon","t12",GRAY,x=380,y=52,width=56,ta="RIGHT")])]
# ----- Standby
stby=[N("image",dict(id="img_foto",src="foto",x=0,y=0)),
 btn(0,0,480,480,[],on_click="- lvgl.page.show: page_home\n- script.execute: sblocca\n- light.turn_on:\n    id: back\n    brightness: !lambda 'return isnan(id(n_luce_att).state) ? 1.0f : id(n_luce_att).state/100.0f;'",bg=0x000000,bg_opa="TRANSP",radius=0),
 obj(0,0,480,110,None,bg_color=0x000000,bg_opa="45%",radius=0,clickable=False),
 lab("--:--","t42",0xFFFFFF,x=24,y=10,id="lbl_sb_ora"),
 lab("","t16",0xFFFFFF,x=26,y=66,id="lbl_sb_data")]
# ----- Dettaglio evento
ev=[*header("Prossimo evento"),
 card(14,76,452,300,[lab(mdi("calendar"),"mdi_56","0xB88A00",x=24,y=22),
   lab("Nessun evento in programma","t24",DARK,x=24,y=104,id="lbl_ev2_tit",width=404,lm="WRAP"),
   lab("","t18",GRAY,x=24,y=190,id="lbl_ev2_sub",width=404,lm="WRAP")])]
# ----- Dettaglio temperature
def tcard(y,nome,vid):
    return card(14,y,452,150,[lab(nome,"t18",GRAY,x=24,y=22),lab("--","t42",DARK,x=24,y=64,id=vid)])
temp=[*header("Temperature in casa"),tcard(76,"Salotto","lbl_t2_sal"),tcard(240,"Caverna","lbl_t2_cav")]
# ----- Notizie e sport
def tab2(id,other,x,t,show,hide,first=False):
    oc=f"""- lvgl.widget.show: {show}
- lvgl.widget.hide: {hide}
- lvgl.widget.update:
    id: {id}
    state:
      checked: true
- lvgl.widget.update:
    id: {other}
    state:
      checked: false"""
    p=dict(state=dict(checked=True)) if first else {}
    return btn(x,4,222,30,[lab(t,"t14",None,align="center")],on_click=oc,radius=15,id=id,bg_opa="TRANSP",text_color=hx(GRAY),checked=dict(bg_opa="COVER",bg_color=DARK,text_color=0xFFFFFF),**p)
ntabs=obj(14,78,452,38,[tab2("tab_nw","tab_sp",4,"Notizie","cont_nw","cont_sp",True),tab2("tab_sp","tab_nw",226,"Sport","cont_sp","cont_nw")],bg_color=0xE3E8F2,radius=19)
def nlist(pref,cid,hidden):
    return obj(0,126,480,288,[card(14,i*57,452,52,[lab("","t14",DARK,x=14,y=7,id=f"{pref}_{i}",width=424,height=40,lm="DOT")],radius=16,shadow_width=8) for i in range(5)],id=cid,bg_opa="TRANSP",clickable=False,hidden=hidden)
news_p=[*header("Notizie"),ntabs,nlist("lbl_nw","cont_nw",False),nlist("lbl_sp","cont_sp",True)]
pages=[page("page_home","nav_home",home),page("page_pul","nav_pul",pul),page("page_luci","nav_luci",luci),page("page_meteo","nav_met",meteo),page("page_3d","nav_3d",p3d),page("page_mus","nav_mus",med),page("page_ev","d",ev),page("page_temp","d",temp),page("page_news","d",news_p),page("page_standby",None,stby)]
w(f'''lvgl:
  displays:
    - tft
  touchscreens:
    - touch
  bg_color: 0xF4F6FB
  text_color: 0x101828
  default_font: t16
  on_idle:
    timeout: !lambda 'return (isnan(id(n_stb_sec).state) ? 60 : (int) id(n_stb_sec).state) * 1000;'
    then:
      - if:
          condition:
            lambda: 'return id(ts_stb_on).state != "off";'
          then:
            - script.execute: aggiorna_foto
            - lvgl.page.show: page_standby
            - light.turn_on:
                id: back
                brightness: !lambda 'return isnan(id(n_luce_stb).state) ? 0.4f : id(n_luce_stb).state/100.0f;'
  top_layer:
    widgets:
{navbar(6)}
{blocker(6)}
  pages:
''')
w("\n".join(pages)+"\n")
_t="".join(x if x.endswith("\n") else x+"\n" for x in o)
import re as _re
_m=_re.search(r"\nbinary_sensor:\n(.*?)(?=\n[a-z_]+:\n|\Z)",_t,_re.S)
_t=_t[:_m.start(1)]+_m.group(1).replace("\n    entity_id:","\n    trigger_on_initial_state: true\n    entity_id:")+_t[_m.end(1):]
open("schermo-casa.yaml","w").write(_t)
print("ok",sum(len(x) for x in o))
