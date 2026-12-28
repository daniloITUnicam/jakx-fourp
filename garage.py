"""Second pass through the native garage, adapted from JakX-4P garage.c."""

WORLD_CODE = """
;; Only use the two original local player indices while previewing models.
;; Store value copies of the staging records, never process handles.
(define *four-picks* (new 'static 'inline-array net-world-staging-player 4))
(define *four-picked* 0)
(defun four-picked? ((id int))
  (and (= *game-mode* 'single-event) (>= id 16) (< id (+ 16 *four-picked*))))

(defun four-apply-picks! ((world net-world))
  (when (= *game-mode* 'single-event)
    (dotimes (i *four-picked*)
      (let* ((id (+ 16 i))
             (rec (-> *four-picks* (+ 2 i)))
             (dst (-> world net-state players id)))
        (set-assigned-driver world (-> rec desired-driver-selection) id)
        (set! (-> dst desired-driver-selection) (-> rec desired-driver-selection))
        (set! (-> dst vehicle-selection) (-> rec vehicle-selection))
        (set! (-> dst vehicle-load-parts) (-> rec vehicle-load-parts))
        (set! (-> dst vehicle-tuning-info) (-> rec vehicle-tuning-info))
        (set! (-> dst base-color) (-> rec base-color))
        (set! (-> dst stripe-color) (-> rec stripe-color)))))
  (none))
"""

GARAGE_CODE = """
(defun four-garage-enter! ()
  (set! *four-garage* #t)
  (set! *four-picked* 0)
  (dotimes (i 2)
    (let ((rec (-> *net-world* net-state players i))
          (reserved (+ i 2))
          (driver (get-assigned-driver *net-world* i)))
      (mem-copy! (the-as pointer (-> *four-picks* i)) (the-as pointer rec) 32)
      (set! (-> *four-picks* i desired-driver-selection) driver)
      ;; Reserve the first pair without selecting vehicles in these slots.
      (set! (-> *net-world* net-state players reserved desired-driver-selection) driver)
      (set-assigned-driver *net-world* driver reserved)
      (copy-charp<-charp (-> *net-player-names* reserved name) (-> *net-player-names* i name))
      (net-player-name-method-9 (-> *net-player-names* reserved))
      (set! (-> rec desired-driver-selection) -1)
      (set-assigned-driver *net-world* -1 i)
      (copy-charp<-charp (-> *net-player-names* i name) (-> (if (zero? i) "P3" "P4") data))
      (net-player-name-method-9 (-> *net-player-names* i))))
  (none))

(defun four-garage-leave! ((save? symbol))
  (when *four-garage*
    (set! *four-garage* #f)
    (set! *four-picked* (if save? (- *four-count* 2) 0))
    (dotimes (i 2)
      (let ((rec (-> *net-world* net-state players i))
            (reserved (+ i 2)))
        (when (< i *four-picked*)
          (mem-copy! (the-as pointer (-> *four-picks* reserved)) (the-as pointer rec) 32)
          (set! (-> *four-picks* reserved desired-driver-selection) (get-assigned-driver *net-world* i)))
        (mem-copy! (the-as pointer rec) (the-as pointer (-> *four-picks* i)) 32)
        (set-assigned-driver *net-world* (-> rec desired-driver-selection) i)
        (set-assigned-driver *net-world* -1 reserved)
        (set! (-> *net-world* net-state players reserved desired-driver-selection) -1)
        (copy-charp<-charp (-> *net-player-names* i name) (-> *net-player-names* reserved name))
        (net-player-name-method-9 (-> *net-player-names* i))))
    (update-ai-players *net-world*)
    (update-load-levels *net-world* #f))
  (none))
"""

def apply(edit, after, pad, world, lobby):
    edit(pad, '(defun service-cpads ()', '(define *four-garage* #f)\n(define *four-turn* 0)\n(define *four-count* 1)\n(defun service-cpads ()')
    edit(pad, '(define *four-count* 1)', '', ';; Extra local drivers')
    edit(pad, '  *cpad-list*\n  )',"""  ;; Accept the extra pair's own pads in the two native menu positions.
  (when *four-garage*
    (dotimes (i (- *four-count* 2))
      (let ((a (-> *cpad-list* cpads i)) (b (-> *cpad-list* cpads (+ 2 i))))
        (logior! (-> a button0-rel 0) (-> b button0-rel 0))
        (logior! (-> a button0-abs 0) (-> b button0-abs 0)))))
  *cpad-list*
  )""",'(defun service-cpads')
    edit(world,'(defmethod levels-loaded?',WORLD_CODE+'(defmethod levels-loaded?')
    edit(world,'(not (and (>= s5-2 0) (< s5-2 16)))',
         '(and (>= s5-2 16) (not (four-picked? s5-2)))','(defmethod levels-loaded?')
    edit(world,'      (dotimes (s5-2 s4-3)',"""      (four-apply-picks! this)
      (dotimes (s5-2 s4-3)""",'(defmethod update-ai-players')
    edit(world,'        (let ((s3-5 (+ s5-2 16)))','        (unless (four-picked? (+ 16 s5-2))\n          (let ((s3-5 (+ s5-2 16)))','(defmethod update-ai-players')
    after(world,'(set-ai-vehicle this s3-5)',')','(defmethod update-ai-players')
    edit(world,'(set-player-name this (+ s5-1 16) (-> "CPU" data))',"""(set-player-name this (+ s5-1 16)
              (-> (if (four-picked? (+ 16 s5-1)) (if (zero? s5-1) "P3" "P4") "CPU") data))""")
    after(world,'    (update-ai-players this)',"""
    (when (> *four-picked* 0)
      (dotimes (i *four-count*)
        (let ((id (if (< i 2) i (+ i 14))))
          (format 0 "[FourP] P~D driver ~D car ~D~%" (+ i 1)
                  (get-assigned-driver this id) (-> this net-state players id vehicle-selection)))))""",'(defmethod lock-game')
    start='(defstate personal-selection-pop-up (lobby-menu-manager)'
    after(lobby,':enter (behavior ((arg0 int))','\n    (set! *four-turn* (+ arg0 3))',start)
    edit(lobby,"(('accept)\n          (when #t","""(('accept)
          (when (or (not *four-garage*)
                    (= (get-assigned-driver *net-world* (-> self current-local-player))
                       (-> *menu-driver-array* selection-index)))""",start)
    edit(lobby,start,GARAGE_CODE+start)
    after(lobby,"(set! *four-count* 1)","\n             (set! *four-picked* 0)\n             (set! *four-garage* #f)","(defstate single-event-menu")
    after(lobby,':enter (behavior ()',"""
    (when (and *four-garage* *net-world*) (four-garage-leave! #f))
    (set! *four-picked* 0)""",'(defstate choose-event-menu')
    edit(lobby,'              ((= (-> self current-local-player) 1)',"""              ((and *four-garage* (zero? (-> self current-local-player)))
               (four-garage-leave! #f)
               (set! (-> self spawn-another?) #f)
               (set! (-> self current-local-player) 1)
               (set! (-> self vehicle-selected) (the-as uint -1))
               (go-virtual personal-selection-pop-up 1))
              ((= (-> self current-local-player) 1)""",start)
    edit(lobby,'              ((-> self spawn-another?)',"""              ((and (= *game-mode* 'single-event) (> *four-count* 2)
                    (not *four-garage*) (= (-> self current-local-player) 1))
               (when (kill-menu self #f #f)
                 (four-garage-enter!)
                 (set! (-> self spawn-another?) (= *four-count* 4))
                 (set! (-> self current-local-player) 0)
                 (set! (-> self vehicle-selected) (the-as uint -1))
                 (go-virtual personal-selection-pop-up 0)))
              ((-> self spawn-another?)""",start)
    after(lobby,'                (when (kill-menu self #f #f)\n                  (cond\n                    ((and (not *thrash-level-loader*) (zero? (-> self game-connection-type)))',"""
                     (when *four-garage* (four-garage-leave! #t))""",start)
    after(lobby,'    (init-local-selection self arg0)',"""
    (when *four-garage*
      (format 0 "[FourP] Garage P~D initial driver ~D~%" (+ 3 arg0) (-> *menu-driver-array* selection-index)))""",start)
