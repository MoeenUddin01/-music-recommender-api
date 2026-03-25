import 'dart:convert';
import 'dart:io';

import 'package:audioplayers/audioplayers.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:glassmorphism/glassmorphism.dart';

import 'recommender_service.dart';

void main() {
  runApp(const SongsRedApp());
}

class SongsRedApp extends StatelessWidget {
  const SongsRedApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Songs Red',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        brightness: Brightness.dark,
        scaffoldBackgroundColor: Colors.transparent,
        colorScheme: const ColorScheme.dark(
          primary: Color(0xFF4FC3F7),
          secondary: Color(0xFF0D47A1),
        ),
        fontFamily: 'Roboto',
      ),
      home: const HomeScreen(),
    );
  }
}

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final RecommenderService _recommender = RecommenderService();
  final AudioPlayer _player = AudioPlayer();
  List<String> _songKeys = [];
  bool _loading = true;
  bool _isPlaying = false;
  String _currentSong = '';

  @override
  void initState() {
    super.initState();
    _initData();
    _player.onPlayerStateChanged.listen((s) {
      if (mounted) setState(() => _isPlaying = s == PlayerState.playing);
    });
  }

  @override
  void dispose() {
    _player.dispose();
    super.dispose();
  }

  static const String _songsRoot =
      '/home/moeenuddin/Desktop/Deep_learning/songs_red/data/raw';

  String _resolvePath(String name) {
    final genre = name.split('-').first;
    return '$_songsRoot/$genre/$name';
  }

  Future<void> playSong(String name) async {
    if (_currentSong == name && _isPlaying) {
      await _player.pause();
    } else if (_currentSong == name && !_isPlaying) {
      await _player.resume();
    } else {
      final path = _resolvePath(name);
      if (!File(path).existsSync()) return;
      _currentSong = name;
      await _player.play(DeviceFileSource(path));
    }
  }

  Future<void> _initData() async {
    await _recommender.loadFeatures();
    final raw = await rootBundle.loadString('assets/features.json');
    final Map<String, dynamic> decoded = json.decode(raw);
    setState(() {
      _songKeys = decoded.keys.toList();
      _loading = false;
    });
  }

  void _showBottomSheet(BuildContext context, String songName) {
    final recs = _recommender.getRecs(songName);
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (_) => _RecsSheet(
        songName: songName,
        recs: recs,
        playSong: playSong,
        isPlaying: _isPlaying,
        currentSong: _currentSong,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: const BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [Color(0xFF0A0E1A), Color(0xFF0D1B40), Color(0xFF050810)],
        ),
      ),
      child: Scaffold(
        backgroundColor: Colors.transparent,
        appBar: AppBar(
          backgroundColor: Colors.transparent,
          elevation: 0,
          title: const Text(
            'Songs Red',
            style: TextStyle(
              color: Color(0xFF4FC3F7),
              fontSize: 22,
              fontWeight: FontWeight.w700,
              letterSpacing: 1.4,
            ),
          ),
          centerTitle: true,
        ),
        body: _loading
            ? const Center(
                child: CircularProgressIndicator(color: Color(0xFF4FC3F7)),
              )
            : GridView.builder(
                padding: const EdgeInsets.all(12),
                gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                  crossAxisCount: 2,
                  crossAxisSpacing: 12,
                  mainAxisSpacing: 12,
                  childAspectRatio: 1.1,
                ),
                itemCount: _songKeys.length,
                itemBuilder: (context, index) {
                  final key = _songKeys[index];
                  return _SongTile(
                    songName: key,
                    onTap: () => _showBottomSheet(context, key),
                    onPlay: () => playSong(key),
                  );
                },
              ),
      ),
    );
  }
}

class _SongTile extends StatelessWidget {
  final String songName;
  final VoidCallback onTap;
  final VoidCallback onPlay;

  const _SongTile({
    required this.songName,
    required this.onTap,
    required this.onPlay,
  });

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(16),
      child: Container(
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(16),
          gradient: const LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [Color(0xFF0D2060), Color(0xFF0A1535)],
          ),
          border: Border.all(
            color: const Color(0xFF4FC3F7).withOpacity(0.18),
            width: 1,
          ),
          boxShadow: [
            BoxShadow(
              color: const Color(0xFF4FC3F7).withOpacity(0.08),
              blurRadius: 12,
              offset: const Offset(0, 4),
            ),
          ],
        ),
        padding: const EdgeInsets.all(12),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            GestureDetector(
              onTap: onPlay,
              child: const Icon(
                Icons.play_circle_outline_rounded,
                color: Color(0xFF4FC3F7),
                size: 38,
              ),
            ),
            const SizedBox(height: 10),
            Text(
              songName.replaceAll('.mp3', ''),
              style: const TextStyle(
                color: Colors.white70,
                fontSize: 11.5,
                height: 1.3,
              ),
              textAlign: TextAlign.center,
              maxLines: 3,
              overflow: TextOverflow.ellipsis,
            ),
          ],
        ),
      ),
    );
  }
}

class _RecsSheet extends StatefulWidget {
  final String songName;
  final List<String> recs;
  final Future<void> Function(String) playSong;
  final bool isPlaying;
  final String currentSong;

  const _RecsSheet({
    required this.songName,
    required this.recs,
    required this.playSong,
    required this.isPlaying,
    required this.currentSong,
  });

  @override
  State<_RecsSheet> createState() => _RecsSheetState();
}

class _RecsSheetState extends State<_RecsSheet> {
  late bool _isPlaying;
  late String _currentSong;

  @override
  void initState() {
    super.initState();
    _isPlaying = widget.isPlaying;
    _currentSong = widget.currentSong;
  }

  Future<void> _handlePlay(String name) async {
    await widget.playSong(name);
    if (mounted) {
      setState(() {
        if (_currentSong == name) {
          _isPlaying = !_isPlaying;
        } else {
          _currentSong = name;
          _isPlaying = true;
        }
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final height = MediaQuery.of(context).size.height * 0.62;
    final isCurrentPlaying =
        _currentSong == widget.songName && _isPlaying;

    return GlassmorphicContainer(
      width: double.infinity,
      height: height,
      borderRadius: 24,
      blur: 22,
      alignment: Alignment.bottomCenter,
      border: 1.5,
      linearGradient: LinearGradient(
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
        colors: [
          Colors.white.withOpacity(0.10),
          Colors.white.withOpacity(0.04),
        ],
      ),
      borderGradient: LinearGradient(
        colors: [
          const Color(0xFF4FC3F7).withOpacity(0.55),
          const Color(0xFF1565C0).withOpacity(0.25),
        ],
      ),
      child: Padding(
        padding: const EdgeInsets.fromLTRB(20, 16, 20, 24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Center(
              child: Container(
                width: 40,
                height: 4,
                decoration: BoxDecoration(
                  color: Colors.white24,
                  borderRadius: BorderRadius.circular(2),
                ),
              ),
            ),
            const SizedBox(height: 16),
            Row(
              children: const [
                Icon(Icons.queue_music_rounded,
                    color: Color(0xFF4FC3F7), size: 22),
                SizedBox(width: 8),
                Text(
                  'Now Playing',
                  style: TextStyle(
                    color: Color(0xFF4FC3F7),
                    fontSize: 13,
                    fontWeight: FontWeight.w600,
                    letterSpacing: 1.1,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 6),
            Row(
              children: [
                Expanded(
                  child: Text(
                    widget.songName.replaceAll('.mp3', ''),
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 17,
                      fontWeight: FontWeight.w700,
                    ),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                  ),
                ),
                const SizedBox(width: 12),
                GestureDetector(
                  onTap: () => _handlePlay(widget.songName),
                  child: AnimatedContainer(
                    duration: const Duration(milliseconds: 200),
                    width: 48,
                    height: 48,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: isCurrentPlaying
                          ? const Color(0xFF4FC3F7)
                          : Colors.white12,
                      border: Border.all(
                        color: const Color(0xFF4FC3F7),
                        width: 1.5,
                      ),
                    ),
                    child: Icon(
                      isCurrentPlaying
                          ? Icons.pause_rounded
                          : Icons.play_arrow_rounded,
                      color: isCurrentPlaying
                          ? Colors.black
                          : const Color(0xFF4FC3F7),
                      size: 26,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 18),
            const Text(
              'YOU MIGHT ALSO LIKE',
              style: TextStyle(
                color: Colors.white38,
                fontSize: 11,
                letterSpacing: 1.6,
                fontWeight: FontWeight.w600,
              ),
            ),
            const SizedBox(height: 10),
            Expanded(
              child: ListView.separated(
                itemCount: widget.recs.length,
                separatorBuilder: (_, __) => const Divider(
                  color: Colors.white10,
                  height: 1,
                ),
                itemBuilder: (_, i) {
                  final rec = widget.recs[i];
                  final recPlaying = _currentSong == rec && _isPlaying;
                  return InkWell(
                    onTap: () => _handlePlay(rec),
                    child: ListTile(
                      contentPadding: EdgeInsets.zero,
                      leading: CircleAvatar(
                        backgroundColor: const Color(0xFF0D2060),
                        child: Text(
                          '${i + 1}',
                          style: const TextStyle(
                            color: Color(0xFF4FC3F7),
                            fontWeight: FontWeight.bold,
                            fontSize: 13,
                          ),
                        ),
                      ),
                      title: Text(
                        rec.replaceAll('.mp3', ''),
                        style: TextStyle(
                          color: recPlaying
                              ? const Color(0xFF4FC3F7)
                              : Colors.white70,
                          fontSize: 13.5,
                          fontWeight: recPlaying
                              ? FontWeight.w600
                              : FontWeight.normal,
                        ),
                      ),
                      trailing: Icon(
                        recPlaying
                            ? Icons.pause_circle_outline_rounded
                            : Icons.play_circle_outline_rounded,
                        color: recPlaying
                            ? const Color(0xFF4FC3F7)
                            : Colors.white24,
                      ),
                    ),
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}
