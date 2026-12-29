"""Offline deathmatch slots and per-view player markers."""
LOBBY="engine/ui/menu/lobby-menu-manager.gc"
WORLD="engine/net/net-world.gc"
MENU="engine/ui/menu/menu2.gc"
IND="levels/common/hud-player-indicators.gc"
def apply(files):
    def sub(f,a,b):
        assert files[f].count(a)==1,(f,a)
        files[f]=files[f].replace(a,b)
    sub(LOBBY,'(min (- 6 (-> *num-players-info* current-num)) (-> v1-0 max-cpu))',"""(if (and (= *game-mode* 'single-event) (zero? (-> this game-connection-type))
               (= (the-as int (-> v1-0 net-play-mode)) 4) (= (-> v1-0 max-cpu) 5))
          (- 8 (-> *num-players-info* current-num))
          (min (- 6 (-> *num-players-info* current-num)) (-> v1-0 max-cpu)))""")
    sub(WORLD,'(s3-0\n             (cond\n               ((or (zero? v1-21)',"""(extended? (and (= *game-mode* 'single-event) (= v1-21 4)
                            (= (-> (get-open-task-node-info) max-cpu) 5)))
           (s3-0
             (cond
               ((or (zero? v1-21)""")
    sub(WORLD,'(max 0 (+ (- 1 s5-0) (-> (get-open-task-node-info) max-cpu)))','(if extended? (- 8 s5-0) (max 0 (+ (- 1 s5-0) (-> (get-open-task-node-info) max-cpu))))')
    sub(WORLD,'(- 6 s5-0))))','(- (if extended? 8 6) s5-0))))')
    sub(MENU,'          (format (clear (-> this strings data 0 text)) "~d" (-> s5-0 current-num))',"""(format (clear (-> this strings data 0 text)) "~d"
              (if (and (= *game-mode* 'single-event) (= (-> this selection-type) 'ai-count))
                  (max 0 (- (-> s5-0 current-num) (max 0 (- *four-count* 2))))
                  (-> s5-0 current-num)))""")
    s=files[IND]
    import re
    starts=[m.start() for m in re.finditer(r"(?m)^ +\(new 'static 'hud-indicator\n",s)]
    for i in [8,3]:
        s=s[:starts[i]]+s[starts[i]:starts[i+1]]*2+s[starts[i]:]
    a=s.index('(let ((s5-0 (+',s.index('(defmethod update ((this hud-player-indicators))'))
    b=s.index('(s4-0 0)',a)
    s=s[:a]+"""(let ((s5-0 (if (and (= *four-pair* 1) (four-extra? (+ 16 (view-get-active-index))))
                   (+ 16 (view-get-active-index))
                   (+ (view-get-active-index) (* (if *net-mgr* (-> *net-mgr* game-state local-machine-idx) 0) 2))))
        """+s[b:]
    s=s.replace('(camera-pos)','(if (> *four-active* 2) (-> (view-get-active-math-camera) trans) (camera-pos))').replace('(camera-matrix)','(if (> *four-active* 2) (math-camera-matrix) (camera-matrix))')
    files[IND]=s

    sub(WORLD,"(let ((s3-0 #f))\n    (until #f\n      (set! v1-0 (and (>= arg1 0)", """(let ((s3-0 #f))
    (when (and (= *game-mode* 'single-event) *net-world*
               (= (the-as int (-> *net-world* task-node-info net-play-mode)) 4))
      (let* ((n (length *net-drivers*))
             (start (if (and (>= arg1 0) (< arg1 n)) arg1 (rand-vu-int-count n)))
             (best -1) (least 25))
        (dotimes (i n)
          (let ((candidate (mod (+ start i) n)) (used 0))
            (unless (-> *net-drivers* candidate no-ai)
              (dotimes (k 24)
                (when (and (!= k arg2) (player-idx-vehicle-selected? arg0 k)
                           (= (-> arg0 net-state assigned-drivers-s8 k) candidate))
                  (+! used 1)))
              (when (and (zero? used) (< (if (ai-driver-allowed candidate #t) 0 1) least))
                (set! least (if (ai-driver-allowed candidate #t) 0 1))
                (set! best candidate)))))
        (return best)))
    (until #f
      (set! v1-0 (and (>= arg1 0)""")


    # Share loaded chassis resources only. Each competitor owns its player and car process.
    sub(PLAYER,'(set! (-> *car-level-array* data gp-0 stripe-color quad)',"""(when (>= gp-0 0)
    (set! (-> *car-level-array* data gp-0 stripe-color quad)""")
    a=files[PLAYER].index('(when (>= gp-0 0)')
    b=files[PLAYER].index('(none)',a)
    files[PLAYER]=files[PLAYER][:b]+') '+files[PLAYER][b:]
    score='(set! (-> *net-world* net-state green-room-stats scores (-> this player-num)) (the-as uint (-> this score)))'
    files[PLAYER]=files[PLAYER].replace(score,'(when (and (>= (-> this player-num) 0) (< (-> this player-num) 6)) '+score+')')
    sub(PLAYER,'(setup-spawn-params this arg0 s5-0)',"""(setup-spawn-params this arg0 s5-0)
    (when (and (= *game-mode* 'single-event) (>= (-> this player-id) 16)
               (= (the-as int (-> *net-world* task-node-info net-play-mode)) 4)
               (< (-> *net-world* player-to-vehicle-slot-map-s8 (-> this player-id)) 0))
      (let* ((slot (+ 2 (logand (-> this player-id) 1)))
             (owner (-> *net-world* vehicle-slot-to-player-map-s8 slot)))
        (when (< owner 0) (return #f))
        (set! s4-0 (-> *net-world* net-state players owner vehicle-selection))
        (set! (-> s5-0 level-slot) (+ 6 slot))))""")
PLAYER="engine/net/net-player.gc"

WIDGET="levels/common/hud-widgets.gc"
def align(files):
    s=files[IND].replace('(= *four-pair* 1)','(= *four-pair* 0)').replace('(-> (view-get-active-math-camera) trans)','(-> (view-get-active-math-camera) prev-trans)').replace('(math-camera-matrix)','(-> (view-get-active-math-camera) prev-inv-camera-rot)')
    files[IND]=s.replace('(transform-point-vector! arg1 arg0)',"""(if (and (> *four-active* 2) (= *master-mode* 'game))
      (let ((cam (view-get-active-math-camera)) (saved (new 'stack-no-clear 'matrix)))
        (matrix-copy! saved (-> cam camera-temp))
        (matrix-copy! (-> cam camera-temp) (-> cam prev-camera-temp))
        (transform-point-vector! arg1 arg0)
        (matrix-copy! (-> cam camera-temp) saved))
      (transform-point-vector! arg1 arg0))""")
    a='(defmethod update ((this hud-item-score))'
    s=files[WIDGET].replace(a,a+"""
  (when (and (> *four-active* 2) (= *master-mode* 'game)
             (or (= (-> this initial-player-id) -2) (= (-> this initial-player-id) -3)))
    (let ((i (view-get-active-index)))
      (set! (-> this player-id) (if (and (= *four-pair* 0) (four-extra? (+ i 16))) (+ i 16) i))))""")
    a=s.index('(defmethod update ((this hud-item-score-list))')
    b=s.index('(deftype hud-localized-string',a)
    files[WIDGET]=s[:a]+s[a:b].replace('(when (not (team-has-local-humans? s3-0))','(when (and (< s4-0 (length (-> this items))) (not (team-has-local-humans? s3-0)))').replace('(when (and (team-has-local-humans? s3-1)','(when (and (< s4-0 (length (-> this items))) (team-has-local-humans? s3-1)')+s[b:]
VEH="levels/desert/wvehicle/wvehicle-hud.gc"
RESULT="levels/common/hud-results.gc"
DM="levels/common/net-deathmatch.gc"
def panels(files):
    import re
    # Two HUD processes alternate between four players. Keep the two weapon
    # histories in each widget so the chooser sound only fires on a transition.
    fields={'spinning':('symbol','#f'),'next-change-time':('int32','-1'),
            'weapon-selection':('v-wpn-type','(v-wpn-type none)'),
            'powerup-level':('int32','0'),'overdraw-number':('int32','-1')}
    decl=''.join('   (other-'+k+' '+v[0]+')\n' for k,v in fields.items())
    init=''.join('  (set! (-> this other-'+k+') '+v[1]+')\n' for k,v in fields.items())
    swap=''.join('    (let ((old (-> this '+k+'))) (set! (-> this '+k+') (-> this other-'+k+')) (set! (-> this other-'+k+') old))\n' for k in fields)
    s=files[VEH].replace('   (overdraw-number                   int32)',decl+'   (other-active symbol)\n   (overdraw-number                   int32)')
    a='(defmethod init ((this hud-weapon-field))'
    s=s.replace(a,a+'\n  (set! (-> this other-active) #f)\n'+init)
    a='(defmethod update ((this hud-weapon-field))'
    s=s.replace(a,a+"""
  (let ((lower (and (= *master-mode* 'game) (= *four-pair* 0) (four-extra? (+ 16 (view-get-active-index))))))
    (when (!= lower (-> this other-active))
      (set! (-> this other-active) lower)
"""+swap+"))")
    seek='(seek! (-> this u) s5-0 (* 0.5 (seconds-per-frame)))'
    files[VEH]=s.replace(seek,"(if (> *four-active* 2) (set! (-> this u) s5-0) "+seek+")")
    s=files[WIDGET].replace('(previous-score      int32)','(previous-score      int32) (other-score int32)')
    s=s.replace('(set! (-> this previous-score) -1)','(set! (-> this previous-score) -1) (set! (-> this other-score) -1)')
    s=s.replace('(let ((v1-62 (-> this previous-score)))','(let ((v1-62 (if (four-extra? (-> this player-id)) (-> this other-score) (-> this previous-score))))')
    files[WIDGET]=s.replace('(set! (-> this previous-score) s4-4)','(if (four-extra? (-> this player-id)) (set! (-> this other-score) s4-4) (set! (-> this previous-score) s4-4))')
    s=files[RESULT]
    idx=[m.start() for m in re.finditer(r"(?m)^ +\(new 'static 'hud-rank-name-score\n",s)]
    assert len(idx)==12
    for i in [10,4]:
        s=s[:idx[i]]+s[idx[i]:idx[i+1]]*2+s[idx[i]:]
    a=s.index('(defmethod init ((this hud-results))')
    b=s.index('(- 7 s4-2)',a)
    m=re.sub(r'this items (8|9|10)\b',lambda x:'this items '+str(int(x[1])+2),s[a:b])
    m=m.replace('(- 6 s5-1)','(- 8 s5-1)').replace('(set! (-> s2-1 real-scale) 256)','(set! (-> s2-1 real-scale) (if (> s4-1 6) 185 256))')
    files[RESULT]=s[:a]+m+s[b:].replace('(- 7 s4-2)','(- 9 s4-2)',1)
    files[WIDGET]=files[WIDGET].replace('(s4-4 (calc-team-score (the-as int (-> s3-2 team))))',"""(s4-4 (if (and (= *game-mode* 'single-event) (= (the-as int (-> *net-world* task-node-info net-play-mode)) 4)
                            (not (logtest? (-> *net-world* net-state flags) 4)))
                       (-> s3-2 score) (calc-team-score (the-as int (-> s3-2 team)))))""")
    # Use world-space seat position. Never interpolate between different drivers.
    s=files[IND].replace('(let ((f0-0 (-> this health)))','(let ((f0-0 (if (> *four-active* 2) arg0 (-> this health))))')
    a='(set! (-> (the-as hud-indicator s1-0) target-position quad) (-> (get-trans sv-16 0) quad))'
    assert s.count(a)==1
    s=s.replace(a,"""(if (and (= *game-mode* 'single-event) (> (get-seat-count sv-16) 0))
                        (let ((pos (-> (the-as hud-indicator s1-0) target-position)))
                          (compute-seat-position sv-16 pos 0)
                          (+! (-> pos y) 4096.0))
                        """+a+""")""")
    s=s.replace('(lerp-scale 1.0 0.5 f0-35 409600.0 2457600.0)',"(lerp-scale 1.0 (if (= *game-mode* 'single-event) 0.82 0.5) f0-35 409600.0 2457600.0)")
    s=s.replace('(when (and (-> this fade-at-distance)',"(when (and (!= *game-mode* 'single-event) (-> this fade-at-distance)")
    s=s.replace('(square 61440.0)',"(square (if (= *game-mode* 'single-event) 4096.0 61440.0))").replace('(square 184320.0)',"(square (if (= *game-mode* 'single-event) 24576.0 184320.0))")
    files[IND]=s
    a='(let ((v1-0 (-> this team)))'
    s=files[PLAYER]
    k=s.index(a,s.index('(defmethod setup-car-colors'))
    k=s.index('(let ((gp-0',k)
    files[PLAYER]=s[:k]+"""(when (= *game-mode* 'single-event)
    (case (the-as int (-> this team))
      ((6) (set! (-> this color) (new 'static 'rgba :r #xff :g #xeb :b #x20 :a #x80))
           (set! (-> this font-color) (font-color yellow)))
      ((7) (set! (-> this color) (new 'static 'rgba :r #xff :g #x55 :b #xcc :a #x80))
           (set! (-> this font-color) (font-color pink)))))
  """+s[k:]

SOUND="engine/sound/gsound.gc"
MAIN="engine/game/main.gc"
def audio(files):
    # Audio uses the primary row continuously, including frames that render P3/P4.
    s=files[SOUND]
    a='(defun sound-mp-fix-trans'
    s=s.replace(a,"""(define-extern *four-pair* int)
(defun four-ear-matrix ((index int))
  (let ((cam (view-get-math-camera index)))
    (if (= *four-pair* 1) (-> cam prev-inv-camera-rot) (-> cam inv-camera-rot))))

"""+a)
    s=s.replace('(a1-1 (-> a0-2 trans))','(a1-1 (if (= *four-pair* 1) (-> a0-2 prev-trans) (-> a0-2 trans)))',1)
    s=s.replace('(-> (view-get-math-camera s5-0) camera-rot)','(if (= *four-pair* 1) (matrix-inverse-of-rot-trans! (new \'stack-no-clear \'matrix) (four-ear-matrix s5-0)) (-> (view-get-math-camera s5-0) camera-rot))')
    for i in ['0','arg4']:
        s=s.replace('(-> (view-get-math-camera '+i+') inv-camera-rot)','(four-ear-matrix '+i+')')
    files[SOUND]=s.replace('(-> (view-get-math-camera arg1) trans)','(if (= *four-pair* 1) (-> (view-get-math-camera arg1) prev-trans) (-> (view-get-math-camera arg1) trans))')
    s=files[MAIN]
    a=s.index('(swap-sound-buffers')
    b=s.index('(update-jukebox-music)',a)
    files[MAIN]=s[:a]+s[a:b].replace('(math-camera-matrix)','(four-ear-matrix (view-get-active-index))')+s[b:]
    # Overflow AI drivers have no private portrait texture page.
    import re
    a='(set-player-id! (the-as hud-player-icon (-> this items 0)) (-> s4-0 player-id))'
    s=files[RESULT]
    assert s.count(a)==1
    s=s.replace(a,"""(if (and (= *game-mode* 'single-event) (>= (-> s4-0 player-id) 16)
               (< (-> *net-world* player-to-vehicle-slot-map-s8 (-> s4-0 player-id)) 0))
          (hide (-> this items 0))
          (begin (show (-> this items 0)) """+a+"""))""")
    expr=r'\(\+ \(view-get-active-index\) \(\* \(if \*net-mgr\*\s+\(-> \*net-mgr\* game-state local-machine-idx\)\s+0\s+\)\s+2\s+\)\s+\)'
    files[RESULT]=re.sub(expr,lambda match:"(if (and (= *master-mode* 'game) (= *four-pair* 0) (four-extra? (+ 16 (view-get-active-index)))) (+ 16 (view-get-active-index)) "+match[0]+")",s)
VNET="engine/vehicle/vehicle-net.gc"
CAM="engine/camera/cam-update.gc"
PAD="engine/ps2/pad.gc"
def isolate(files):
    def change(f,a,b,n=1):
        assert files[f].count(a)==n,(f,a)
        files[f]=files[f].replace(a,b)
    change(PAD,'(define *four-pair* 0)','(define *four-intro* #f)\n(define *four-pair* 0)')
    change(PAD,'(set! *four-active* n)','(set! *four-intro* #f)\n  (set! *four-active* n)')
    a='(defstate waiting-game-start (net-game-mgr-deathmatch)'
    i=files[DM].index(a)
    k=files[DM].index(':enter (behavior ()',i)+len(':enter (behavior ()')
    files[DM]=files[DM][:k]+"\n    (set! *four-intro* (> *four-active* 2))"+files[DM][k:]
    k=files[DM].index(':exit (behavior ()',k)+len(':exit (behavior ()')
    files[DM]=files[DM][:k]+"\n    (set! *four-intro* #f)"+files[DM][k:]
    change(CAM,'(and (= *four-pair* 1) (four-extra?', '(and (not *four-intro*) (= *four-pair* 1) (four-extra?')
    # Both rows use the original flyover during the introduction.
    change(CAM,'(= (-> *four-eye-a* w) 1.0)\n                               (or (= *four-active* 3) (= (-> *four-eye-b* w) 1.0))',
           '(or *four-intro* (and (= (-> *four-eye-a* w) 1.0) (or (= *four-active* 3) (= (-> *four-eye-b* w) 1.0))))')
    # One vehicle HUD process is retained per column across respawns.
    a="(send-event (handle->process (-> this hud-hand)) 'hide-and-die)"
    change(VNET,a,'(unless (and (>= (-> this player-id) 0) (< (-> this player-id) 2) (four-extra? (+ 16 (-> this player-id)))) '+a+')',2)
    change(PLAYER,'(kill-vehicle-hud)','(unless (four-extra? (+ 16 (view-get-active-index))) (kill-vehicle-hud))')
    change(PLAYER,'(if (or (= -1 arg0) (= -1 arg1) (= arg0 arg1))','(if (or (four-extra? (+ 16 (view-get-active-index))) (= -1 arg0) (= -1 arg1) (= arg0 arg1))')
    for f,a in [(WIDGET,"(hud-item-event-handler this *current-hud* 0 'score-increment (the-as event-message-block #f))"),
                (VEH,"(hud-item-event-handler this (the-as process #f) 0 'throb (the-as event-message-block #f))"),
                (VEH,'(spawn-part this (-> this part-filled))'),(VEH,'(spawn-part this (-> this part-init))')]:
        change(f,a,'(unless (four-extra? (+ 16 (view-get-active-index))) '+a+')')
    # Clear dead targets and restore layout for indicators that were offscreen
    # or belonged to a different participant in the preceding frame.
    a='(hide-items (the-as hud-indicator (-> this items s4-0)))'
    change(IND,a,"""(set! (-> (the-as hud-indicator (-> this items s4-0)) target) (the-as handle #f))
             """+a)
    a='(set! (-> (the-as hud-indicator s1-0) target) (process->handle sv-16))'
    change(IND,a,a+"""
                    (when (and (= *game-mode* 'single-event) (= (the-as int (-> *net-world* task-node-info net-play-mode)) 4))
                      (set! (-> s1-0 scale) 256)
                      (set! (-> (the-as hud-indicator s1-0) indicator-alpha) 1.0)
                      (mark-size-dirty s1-0)
                      (mark-position-dirty s1-0)
                      (mark-draw-dirty s1-0))""")
    change(IND,'(if (= (-> *viewport-array* mode) (viewport-mode single))',"(if (or (= *game-mode* 'single-event) (= (-> *viewport-array* mode) (viewport-mode single)))")
    # Main runs after update-camera. Filters 0/1 belong to the native players.
    # Keep global transitions (2) and never copy per-player flashes below.

    a='(with-dma-buffer-add-bucket ((s4-0 (-> *display* frames (-> *display* on-screen) global-buf))'
    k=files[MAIN].index(a,files[MAIN].index('(defmethod draw ((this screen-filter))'))
    files[MAIN]=files[MAIN][:k]+'''(when (and (= *four-pair* 1)
               (or (= this (-> *screen-filter-array* 0))
                   (and (= *four-active* 4) (= this (-> *screen-filter-array* 1)))))
      (return 0))
    '''+files[MAIN][k:]
    # HUD layout precedes draw. Refresh targets before sizing the seven markers.
    s=files[IND]
    a='(defmethod update ((this hud-player-indicators))'
    b='  ((method-of-type hud-item-group update) this)'
    i=s.index(a)
    k=s.index(b,i)
    body=s[i+len(a):k]
    s=s[:i]+"""(defun four-trackers! ((this hud-player-indicators))"""+body+"""  (none))

(defmethod update-size ((this hud-player-indicators) (scale float))
  (when (> *four-active* 2) (four-trackers! this))
  ((method-of-type hud-item-group update-size) this scale)
  (none))

"""+a+"""
  (when (<= *four-active* 2) (four-trackers! this))
"""+s[k:]
    import re
    files[IND],n=re.subn(r"(new 'static 'hud-player-indicators\s+:scale #x100\s+:flags \(hud-item-flag bit17)\)",r"\1 bit16 bit18)",s)
    assert n==2
    # Keep the flyover but use the corresponding driver's car for the close-up.
    for car in ['s1-1','s3-2']:
        a='(cam-battle-intro-player-update f30-0 '+car+' #t)'
        change('levels/common/net-game-mgr.gc',a,"""(let* ((id (+ 16 (view-get-active-index)))
                              (target (if (and *four-intro* (zero? *four-pair*) (four-extra? id) (-> *net-players* id))
                                          (get-vehicle (-> *net-players* id)) #f)))
                         (cam-battle-intro-player-update f30-0 (if target (the-as vehicle target) """+car+""") #t))""")
