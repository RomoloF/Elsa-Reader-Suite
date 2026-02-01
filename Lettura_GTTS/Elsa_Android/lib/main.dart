import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:file_picker/file_picker.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:syncfusion_flutter_pdf/pdf.dart';

void main() {
  runApp(const ElsaApp());
}

class ElsaApp extends StatelessWidget {
  const ElsaApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Elsa Mobile',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        brightness: Brightness.dark,
        primaryColor: Colors.greenAccent,
        scaffoldBackgroundColor: const Color(0xFF0F172A),
        textTheme: GoogleFonts.interTextTheme(ThemeData.dark().textTheme),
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
  final FlutterTts tts = FlutterTts();
  String _currentText = "Benvenuto in Elsa Reader. Carica un file per iniziare l\'ascolto.";
  bool _isPlaying = false;
  bool _isLoading = false;
  double _speed = 1.0;

  @override
  void initState() {
    super.initState();
    initTts();
  }

  initTts() async {
    await tts.setLanguage("it-IT");
    await tts.setPitch(1.0);
    tts.setCompletionHandler(() => setState(() => _isPlaying = false));
  }

  Future _speak() async {
    if (_currentText.isNotEmpty) {
      await tts.setSpeechRate(_speed / 2);
      await tts.speak(_currentText);
      setState(() => _isPlaying = true);
    }
  }

  Future _stop() async {
    await tts.stop();
    setState(() => _isPlaying = false);
  }

  Future _pickFile() async {
    FilePickerResult? result = await FilePicker.platform.pickFiles(
      type: FileType.custom,
      allowedExtensions: ['pdf', 'txt'],
    );

    if (result != null) {
      setState(() => _isLoading = true);
      File file = File(result.files.single.path!);
      String extractedText = "";

      try {
        if (result.files.single.extension == 'pdf') {
          final PdfDocument document = PdfDocument(inputBytes: file.readAsBytesSync());
          extractedText = PdfTextExtractor(document).extractText();
          document.dispose();
        } else {
          extractedText = await file.readAsString();
        }

        setState(() {
          _currentText = extractedText.isNotEmpty ? extractedText : "Nessun testo trovato.";
          _isLoading = false;
        });
      } catch (e) {
        setState(() {
          _currentText = "Errore: $e";
          _isLoading = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text("ELSA MOBILE", style: TextStyle(fontWeight: FontWeight.bold, letterSpacing: 2)),
        backgroundColor: Colors.transparent,
        elevation: 0,
        centerTitle: true,
      ),
      body: Padding(
        padding: const EdgeInsets.all(20.0),
        child: Column(
          children: [
            Expanded(
              child: Container(
                width: double.infinity,
                padding: const EdgeInsets.all(20),
                decoration: BoxDecoration(
                  color: const Color(0xFF1E293B),
                  borderRadius: BorderRadius.circular(24),
                ),
                child: _isLoading 
                  ? const Center(child: CircularProgressIndicator(color: Colors.greenAccent)) 
                  : SingleChildScrollView(child: Text(_currentText, style: const TextStyle(fontSize: 16))),
              ),
            ),
            const SizedBox(height: 20),
            _buildControls(),
          ],
        ),
      ),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: _pickFile,
        label: const Text("CARICA"),
        icon: const Icon(Icons.add),
        backgroundColor: Colors.greenAccent,
        foregroundColor: Colors.black,
      ),
    );
  }

  Widget _buildControls() {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(color: const Color(0xFF1E293B), borderRadius: BorderRadius.circular(24)),
      child: Column(
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceEvenly,
            children: [
              IconButton(icon: Icon(_isPlaying ? Icons.pause : Icons.play_arrow), iconSize: 48, color: Colors.greenAccent, onPressed: _isPlaying ? _stop : _speak),
              IconButton(icon: const Icon(Icons.stop), iconSize: 32, color: Colors.redAccent, onPressed: _stop),
            ],
          ),
          Slider(value: _speed, min: 0.5, max: 2.0, onChanged: (v) => setState(() => _speed = v)),
          Text("${_speed.toStringAsFixed(1)}x Speed", style: const TextStyle(color: Colors.grey)),
        ],
      ),
    );
  }
}
