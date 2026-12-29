"""Jak X offline couch play for OpenGOAL v0.4.3."""
from pathlib import Path
import sys
import re
import json
import garage
import offline

PAD = "engine/ps2/pad.gc"
VP = "engine/gfx/viewport.gc"
BG = "engine/gfx/background/background.gc"
CAM = "engine/camera/cam-update.gc"
NET = "levels/common/net-game-mgr.gc"
UI = "engine/ui/menu/"
MENU = UI+"menu2.gc"
LOBBY = UI+"lobby-menu-manager.gc"
CAR = "levels/desert/wvehicle/wvehicle"
FILES = [PAD,VP,BG,CAM,NET,MENU,LOBBY,CAR+".gc",CAR+"-ai.gc",CAR+"-race.gc"]
WORLD = "engine/net/net-world.gc"
HUD = [CAR+"-hud.gc", "levels/common/hud-widgets.gc"]
FILES += [WORLD, *HUD]
FILES += [offline.IND, offline.PLAYER, offline.SOUND, offline.MAIN, offline.RESULT]
CASH = "levels/common/hud-cash.gc"
FILES.extend([CASH,offline.VNET,offline.DM])
FILES.append("game.gp")
TEXT_PROJECT = "game/assets/jakx/game_text.gp"
LABELS = {
    0: ("Multiplayer", "Players"),
    1: ("Multijoueur", "Joueurs"),
    2: ("Mehrspieler", "Spieler"),
    3: ("Multijugador", "Jugadores"),
    4: ("Multigiocatore", "Giocatori"),
    8: ("НЕСКОЛЬКО ИГРОКОВ", "ИГРОКИ"),
    9: ("Multijogador", "Jogadores"),
    10: ("Meerdere spelers", "Spelers"),
    11: ("Multiplayer", "Players"),
    12: ("Moninpeli", "Pelaajat"),
    13: ("Flerspelarläge", "Spelare"),
    14: ("Flere spillere", "Spillere"),
    15: ("Flerspiller", "Spillere"),
    16: ("Multijogador", "Jogadores"),
    17: ("Többjátékos mód", "Játékosok"),
    18: ("Multijugador", "Jugadors"),
    19: ("Fjölspilun", "Spilarar"),
    20: ("Gra wieloosobowa", "Gracze"),
    21: ("Keli žaidėjai", "Žaidėjai"),
    22: ("Hra více hráčů", "Hráči"),
    23: ("Više igrača", "Igrači"),
    24: ("Multixogador", "Xogadores"),
}

GLOBALS = """
;; Extra local drivers occupy CPU slots 16 and 17. Only two views are live
;; per frame. Use value copies for the chase cameras, never retained actors.
(define *four-count* 1)
(define *four-active* 0)
(define *four-pair* 0)
(define *four-cam-a* (new 'global 'matrix))
(define *four-cam-b* (new 'global 'matrix))
(define *four-eye-a* (new 'global 'vector))
(define *four-eye-b* (new 'global 'vector))
(defun four-extra? ((id int))
  (and (> *four-active* 2) (>= id 16) (< id (+ 14 *four-active*))))
(defun four-reset! ((n int))
  (set! *four-active* n)
  (set! *four-pair* 0)
  (set! (-> *four-eye-a* w) 0.0)
  (set! (-> *four-eye-b* w) 0.0)
  (none))
"""

CHASE = """
(defun four-chase! ((id int) (p vector) (q quaternion))
  (let* ((cam (if (= id 16) *four-cam-a* *four-cam-b*))
         (eye (if (= id 16) *four-eye-a* *four-eye-b*))
         (fx (* 2.0 (+ (* (-> q x) (-> q z)) (* (-> q w) (-> q y)))))
         (fz (- 1.0 (* 2.0 (+ (* (-> q x) (-> q x)) (* (-> q y) (-> q y))))))
         (len (sqrtf (+ (* fx fx) (* fz fz)))))
    (when (> len 0.05)
      (set! fx (/ fx len))
      (set! fz (/ fz len))
      (when (= (-> eye w) 1.0)
        (set! fx (- (* fx 0.16) (* (-> cam rvec z) 0.84)))
        (set! fz (+ (* fz 0.16) (* (-> cam rvec x) 0.84)))
        (set! len (sqrtf (+ (* fx fx) (* fz fz))))
        (set! fx (/ fx len))
        (set! fz (/ fz len)))
      (when (= (-> eye w) 0.0)
        (format 0 "[FourP] P~D camera ready, vehicle id ~D~%" (- id 13) id))
      (set-vector! eye (- (-> p x) (* fx 47104.0)) (+ (-> p y) 17203.2)
                       (- (-> p z) (* fz 47104.0)) 1.0)
      (set-vector! (-> cam rvec) fz 0.0 (- fx) 0.0)
      (set-vector! (-> cam uvec) (* fx 0.202606) 0.97926 (* fz 0.202606) 0.0)
      (set-vector! (-> cam fvec) (* fx 0.97926) -0.202606 (* fz 0.97926) 0.0)
      (set-vector! (-> cam trans) 0.0 0.0 0.0 1.0)))
  (none))

(defun four-controls! ((car wvehicle))
  (let ((id (the-as int (-> car player-id))))
    (cond
      ((four-extra? id)
       (four-chase! id (-> car root trans) (-> car root rotation))
       (control-hook-player car))
      (else ((-> car control-hook) car))))
  (none))
"""

def apply(data, source=None):
    target = data/"goal_src/jakx"
    original = (source or data)/"goal_src/jakx"
    files = {f:(original/f).read_text(encoding="utf-8") for f in FILES}
    project = (original.parents[1]/TEXT_PROJECT).read_text(encoding="utf-8")
    additions = []
    for lang,(multi,players) in LABELS.items():
        name = f"game/assets/jakx/text/fourp-{lang}.json"
        additions.append(f"""  (file-json {lang} jakx "common" '("{name}"))""")
        (data/name).parent.mkdir(exist_ok=True,parents=True)
        (data/name).write_text(json.dumps({"1900":multi,"1901":players},ensure_ascii=False),encoding="utf-8")
    (data/TEXT_PROJECT).write_text(project.rstrip()[:-1] + "\n".join(additions) + "\n  )\n",encoding="utf-8")
    # Additional OpenGOAL languages use the engine's English fallback for other text.
    anchor = '"$OUT/iso/11COMMON.TXT"'
    assert files["game.gp"].count(anchor)==3
    files["game.gp"]=files["game.gp"].replace(anchor,anchor+''.join(
        f'\n   "$OUT/iso/{lang}COMMON.TXT"' for lang in LABELS if lang>11))
    def edit(f,old,new,start=''):
        s=files[f]
        pos=s.index(old,s.index(start))
        files[f]=s[:pos]+new+s[pos+len(old):]
    def after(f,old,add,start=''):
        edit(f,old,old+add,start)
    edit(PAD,"cpad-info  2)","cpad-info  4)")
    edit(PAD,"gp-0 num-cpads) 2","gp-0 num-cpads) 4")
    after(PAD,"(set! (-> gp-0 cpads 1) (new 'global 'cpad-info 1))","""
    (set! (-> gp-0 cpads 2) (new 'global 'cpad-info 2))
    (set! (-> gp-0 cpads 3) (new 'global 'cpad-info 3))""")
    files[PAD]+=GLOBALS
    after(VP,'(defmethod viewport-array-method-9 ((this viewport-array) (arg0 int))',
          '\n  (when (zero? arg0) (four-reset! 0))')
    edit(VP,'(set! (-> this ratio-x) 0.5)','(set! (-> this ratio-x) (if (> *four-active* 2) 1.0 0.5))')
    edit(VP,'(the float (-> v1-41 screen-sx))',
         '(if (> *four-active* 2) 256.0 (the float (-> v1-41 screen-sx)))')
    edit(WORLD, '(s4-3 (max 0 (min s3-0 (- 6 s5-0))))', """(s4-3 (max 0 (min (if (and (= *game-mode* 'single-event) (= s5-0 2)
                                          (> *four-count* 2))
                                     (max s3-0 (- *four-count* 2)) s3-0)
                                 (- 6 s5-0))))""", '(defmethod update-ai-players')
    edit(NET,'(case *view-count*',"""(four-reset! (if (and (= *view-count* 2) (= *game-mode* 'single-event)
                          (> *four-count* 2) (player-idx-vehicle-selected? *net-world* 16)
                          (or (= *four-count* 3) (player-idx-vehicle-selected? *net-world* 17)))
                      *four-count* 0))
  (when (> *four-count* 2)
    (format 0 "[FourP] mode ~A requested ~D active ~D~%" *game-mode* *four-count* *four-active*))
  (case *view-count*""",'(defmethod setup-viewports')
    edit(NET,'(case (get-aspect-ratio)',"(case (if (> *four-active* 2) 'aspect16x9 (get-aspect-ratio))",'(defmethod setup-viewports')
    edit(BG,'(set! (-> rect 6) 0)',"(set! (-> rect 6) (if (= *master-mode* 'game) *four-active* 0))")
    edit(BG,'(set! (-> rect 7) 0)','(set! (-> rect 7) *four-pair*)')
    after(CAM,'(defun update-camera ()',"""
  (when (zero? (view-get-active-index))
    (set! *four-pair* (if (and (> *four-active* 2) (= *master-mode* 'game)
                               (= (-> *four-eye-a* w) 1.0)
                               (or (= *four-active* 3) (= (-> *four-eye-b* w) 1.0)))
                          (- 1 *four-pair*) 0)))""")
    edit(CAM,'((and (view-get-active-camera-combiner) (not *external-cam-mode*))',"""((and (= *four-pair* 1) (four-extra? (+ 16 (view-get-active-index))))
           (let ((first? (zero? (view-get-active-index))))
             (set! (-> gp-0 fov) 11650.845)
             (set! (-> gp-0 trans quad) (-> (if first? *four-eye-a* *four-eye-b*) quad))
             (matrix*! (-> gp-0 inv-camera-rot) (the-as matrix (-> s5-5 tv))
                       (if first? *four-cam-a* *four-cam-b*))
             (matrix-copy! *save-camera-inv-rot* (-> gp-0 inv-camera-rot))))
          ((and (view-get-active-camera-combiner) (not *external-cam-mode*))""",'(defun update-camera')
    edit(CAR+'.gc','''(let ((s3-0 (view-get-active-index))
        (s4-0 (-> this view control-scheme))''','''(let* ((id (the-as int (-> this player-id)))
        (s3-0 (if (four-extra? id) (- id 14) (view-get-active-index)))
        (s4-0 (if (four-extra? id) (-> *views* 0 control-scheme) (-> this view control-scheme)))''','(defmethod read-player-controls')
    for suffix in ['-ai.gc','-race.gc']:
        edit(CAR+suffix,'((-> this control-hook) this)','(four-controls! this)')
    edit(CAR+'-ai.gc','(defmethod ai-driving-post',CHASE+'(defmethod ai-driving-post')
    # Only redirect HUD reads of the local net player, never view-array indexes.
    for hud in HUD:
        pattern = (r'(\(-> \*net-players\*\s+)(\(\+ \(view-get-active-index\) \(\* \(if \*net-mgr\*'
                   r'\s+\(-> \*net-mgr\* game-state local-machine-idx\)\s+0\s+\)\s+2\s+\)\s+\))')
        files[hud], n = re.subn(pattern,
            # HUD is queued before update-camera toggles the row for this frame.
            r"\1(if (and (= *master-mode* 'game) (= *four-pair* 0) (four-extra? (+ 16 (view-get-active-index)))) "
            r'(+ 16 (view-get-active-index)) \2)',files[hud])
        assert n >= 4
    edit(CAR+'-race.gc','  (update-race-physics-enable! this)',"""  (if (four-extra? (the-as int (-> this player-id)))
      (enable-physics this)
      (update-race-physics-enable! this))""",'(defmethod race-post (')
    # Match the PCSX2 mod's two labels and numeric selection in the native font.
    # The stock text-ID refresh runs after the layout pass.
    after(MENU,'  (update-text-ids this)',"""
  (when (and (= *game-mode* 'single-event) (-> this strings) (> (-> this strings length) 0))
    (let ((out (-> this strings data 0 text))
          (ids (-> this info-ptr text-ids)))
      (cond
        ((and *four-garage* (= (-> this info-ptr strings-info 0 id) (text-id lobby-choose-driver-and-car)))
         (format (clear out) "P~D  ~S" *four-turn* (lookup-text! *common-text* (text-id lobby-choose-driver-and-car) #f)))
        ((= ids '*screen-mode-ids*)
         (format (clear out) "~d" *four-count*))
        ((and (= ids '*menu-split-selection-string*) (-> this text-ids)
              (= (the-as uint (-> this text-ids 0)) 1636))
         (copy-string<-string out (lookup-text! *common-text* (the-as text-id #x1900) #f)))
        ((= (-> this info-ptr strings-info 0 id) (text-id lobby-screen-mode))
         (copy-string<-string out (lookup-text! *common-text* (the-as text-id #x1901) #f))))))""",'(defmethod update-strings ((this string-menu))')
    after(LOBBY,"(set! *game-mode* 'single-event)","\n             (set! *four-count* 1)")
    for n in (1,2):
        after(LOBBY,f'(set! (-> self local-players) {n})',f'\n               (set! *four-count* {n})','(defstate num-local-players')
    start="(('local-players)\n                  (case (-> block param 1)"
    edit(LOBBY,"((= (-> self local-players) 1)", """((and (= *game-mode* 'single-event) (= (-> self local-players) 2)
                             (= (-> block param 1) 'next)
                             (< *four-count* (min 4 (+ 2 (-> *ai-num-players-info* max)))))
                        (set! *four-count* (+ (max 2 *four-count*) 1)))
                       ((and (= *game-mode* 'single-event) (> *four-count* 2)
                             (= (-> block param 1) 'previous))
                        (set! *four-count* (- *four-count* 1)))
                       ((= (-> self local-players) 1)""",start)
    after(LOBBY,'(set! (-> self local-players) 2)',"""
                            (set! *four-count*
                              (if (and (= *game-mode* 'single-event) (= (-> block param 1) 'previous))
                                  (min 4 (+ 2 (max 0 (-> *ai-num-players-info* max)))) 2))""",start)
    after(LOBBY,'(set! (-> self local-players) 1)','\n                         (set! *four-count* 1)',start)
    after(LOBBY,'(set! *lobby-local-players* (-> self local-players))',"""
                     (when (= *game-mode* 'single-event)
                       (update-human-slots self #t)
                       (update-ai-slots self #t))""",start)
    edit(LOBBY,'(set! (-> *ai-num-players-info* min) 0)',"""(when (and (= *game-mode* 'single-event) (> *four-count* 2))
    (set! *four-count* (min *four-count* (+ 2 (max 0 (-> *ai-num-players-info* max))))))
  (set! (-> *ai-num-players-info* min)
        (if (= *game-mode* 'single-event) (max 0 (- *four-count* 2)) 0))""",'(defmethod update-human-slots')
    clamp="""  (when (and (= *game-mode* 'single-event) (> *four-count* 2)
             (< (-> *ai-num-players-info* current-num) (- *four-count* 2)))
    (set! (-> *ai-num-players-info* current-num) (- *four-count* 2)))
"""
    for method in ['update-human-slots','update-ai-slots']:
        edit(LOBBY,'  (none)\n  )',clamp+'  (none)\n  )','(defmethod '+method+' ')
    garage.apply(edit,after,PAD,WORLD,LOBBY)
    offline.apply(files)
    offline.align(files)
    offline.panels(files)
    offline.audio(files)
    offline.isolate(files)
    # Display each driver's stats without redirecting the two profile payouts.
    edit(CASH, '(update-stat-text this (-> this stat-type) s5-0)', """(let* ((id (+ 16 (view-get-active-index)))
             (extra (and (= *master-mode* 'game) (= *four-pair* 0) (four-extra? id) (-> *net-players* id))))
        (update-stat-text this (-> this stat-type) (if extra (-> *net-players* id) s5-0)))""")
    for name,s in files.items():
        path=target/name
        path.parent.mkdir(parents=True,exist_ok=True)
        if not path.exists() or path.read_text(encoding="utf-8") != s:
            path.write_text(s,encoding="utf-8",newline="\n")

if __name__=="__main__":
    apply(Path(sys.argv[1]), Path(sys.argv[2]))
