"""
Test Manager - จัดการการทดสอบและประเมินผลโมเดล
"""

import torch
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from PIL import Image
import logging

logger = logging.getLogger('OCR.TestManager')

@dataclass
class InferenceResult:
    """ผลลัพธ์จาก inference"""
    predicted_text: str
    confidence: float
    inference_time_ms: float
    image_path: Optional[str] = None

@dataclass
class EvaluationMetrics:
    """Metrics สำหรับการประเมินผล"""
    cer: float  # Character Error Rate
    wer: float  # Word Error Rate
    accuracy: float
    avg_confidence: float
    avg_inference_time_ms: float
    total_samples: int

@dataclass
class ErrorAnalysis:
    """การวิเคราะห์ errors"""
    substitution_errors: int
    insertion_errors: int
    deletion_errors: int
    common_mistakes: Dict[str, int]
    worst_predictions: List[Tuple[str, str, str, float]]  # (image, pred, truth, cer)


class TestManager:
    """จัดการการทดสอบและประเมินผล"""
    
    def __init__(self):
        """Initialize TestManager"""
        self.current_model = None
        self.current_processor = None
        logger.info("TestManager initialized")
    
    def set_model(self, model, processor):
        """
        ตั้งค่าโมเดลสำหรับ inference
        
        Args:
            model: โมเดล
            processor: processor
        """
        self.current_model = model
        self.current_processor = processor
        logger.info("Model set for testing")
    
    def run_inference(self, image_path: str) -> InferenceResult:
        """
        รัน inference บนภาพเดียว
        
        Args:
            image_path: path ของภาพ
            
        Returns:
            InferenceResult object
        """
        if self.current_model is None or self.current_processor is None:
            raise ValueError("Model not set. Call set_model() first.")
        
        logger.info(f"Running inference on: {image_path}")
        
        try:
            # โหลดภาพ
            image = Image.open(image_path).convert('RGB')
            
            # เริ่มจับเวลา
            start_time = time.time()
            
            # Process image
            inputs = self.current_processor(
                images=image,
                return_tensors="pt"
            ).to(self.current_model.device)
            
            # Generate
            with torch.no_grad():
                outputs = self.current_model.generate(
                    **inputs,
                    max_length=512,
                    do_sample=False
                )
            
            # Decode
            predicted_text = self.current_processor.decode(
                outputs[0],
                skip_special_tokens=True
            )
            
            # คำนวณเวลา
            inference_time = (time.time() - start_time) * 1000  # ms
            
            # คำนวณ confidence (simplified)
            confidence = 0.95  # TODO: Implement proper confidence calculation
            
            result = InferenceResult(
                predicted_text=predicted_text,
                confidence=confidence,
                inference_time_ms=inference_time,
                image_path=image_path
            )
            
            logger.info(f"Inference completed in {inference_time:.2f}ms")
            return result
            
        except Exception as e:
            logger.error(f"Inference failed: {e}")
            raise
    
    def batch_inference(
        self,
        image_paths: List[str],
        batch_size: int = 8
    ) -> List[InferenceResult]:
        """
        รัน inference บนหลายภาพ
        
        Args:
            image_paths: list ของ image paths
            batch_size: ขนาด batch
            
        Returns:
            List ของ InferenceResult
        """
        logger.info(f"Running batch inference on {len(image_paths)} images")
        
        results = []
        
        for i in range(0, len(image_paths), batch_size):
            batch_paths = image_paths[i:i+batch_size]
            
            for image_path in batch_paths:
                try:
                    result = self.run_inference(image_path)
                    results.append(result)
                except Exception as e:
                    logger.error(f"Failed to process {image_path}: {e}")
                    # Add error result
                    results.append(InferenceResult(
                        predicted_text="",
                        confidence=0.0,
                        inference_time_ms=0.0,
                        image_path=image_path
                    ))
        
        logger.info(f"Batch inference completed: {len(results)} results")
        return results
    
    def calculate_cer(self, prediction: str, ground_truth: str) -> float:
        """
        คำนวณ Character Error Rate
        
        Args:
            prediction: ข้อความที่ predict
            ground_truth: ข้อความจริง
            
        Returns:
            CER (0.0 - 1.0)
        """
        try:
            import Levenshtein
            distance = Levenshtein.distance(prediction, ground_truth)
            cer = distance / max(len(ground_truth), 1)
            return cer
        except ImportError:
            # Fallback: simple character-level comparison
            if len(ground_truth) == 0:
                return 0.0 if len(prediction) == 0 else 1.0
            
            # Simple edit distance
            m, n = len(prediction), len(ground_truth)
            dp = [[0] * (n + 1) for _ in range(m + 1)]
            
            for i in range(m + 1):
                dp[i][0] = i
            for j in range(n + 1):
                dp[0][j] = j
            
            for i in range(1, m + 1):
                for j in range(1, n + 1):
                    if prediction[i-1] == ground_truth[j-1]:
                        dp[i][j] = dp[i-1][j-1]
                    else:
                        dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])
            
            return dp[m][n] / n
    
    def calculate_wer(self, prediction: str, ground_truth: str) -> float:
        """
        คำนวณ Word Error Rate
        
        Args:
            prediction: ข้อความที่ predict
            ground_truth: ข้อความจริง
            
        Returns:
            WER (0.0 - 1.0)
        """
        pred_words = prediction.split()
        truth_words = ground_truth.split()
        
        if len(truth_words) == 0:
            return 0.0 if len(pred_words) == 0 else 1.0
        
        # Use CER logic but on words
        try:
            import Levenshtein
            distance = Levenshtein.distance(' '.join(pred_words), ' '.join(truth_words))
            wer = distance / max(len(' '.join(truth_words)), 1)
            return wer
        except ImportError:
            # Simple word-level comparison
            correct = sum(1 for p, t in zip(pred_words, truth_words) if p == t)
            wer = 1.0 - (correct / len(truth_words))
            return wer
    
    def evaluate_model(
        self,
        test_data: List[Dict],
        ground_truths: Optional[List[str]] = None
    ) -> EvaluationMetrics:
        """
        ประเมินโมเดลด้วย test set
        
        Args:
            test_data: list ของ test items (with image_path)
            ground_truths: list ของ ground truth texts (optional)
            
        Returns:
            EvaluationMetrics object
        """
        logger.info(f"Evaluating model on {len(test_data)} samples")
        
        # Run inference on all samples
        image_paths = [item.image_path if hasattr(item, 'image_path') else item['image_path'] 
                      for item in test_data]
        results = self.batch_inference(image_paths)
        
        # Calculate metrics
        total_cer = 0.0
        total_wer = 0.0
        total_confidence = 0.0
        total_time = 0.0
        correct = 0
        
        if ground_truths is None:
            ground_truths = [item.text if hasattr(item, 'text') else item['text'] 
                           for item in test_data]
        
        for result, truth in zip(results, ground_truths):
            cer = self.calculate_cer(result.predicted_text, truth)
            wer = self.calculate_wer(result.predicted_text, truth)
            
            total_cer += cer
            total_wer += wer
            total_confidence += result.confidence
            total_time += result.inference_time_ms
            
            if result.predicted_text == truth:
                correct += 1
        
        n = len(results)
        
        metrics = EvaluationMetrics(
            cer=total_cer / n,
            wer=total_wer / n,
            accuracy=correct / n,
            avg_confidence=total_confidence / n,
            avg_inference_time_ms=total_time / n,
            total_samples=n
        )
        
        logger.info(f"Evaluation complete: CER={metrics.cer:.4f}, WER={metrics.wer:.4f}, Acc={metrics.accuracy:.4f}")
        return metrics
    
    def compare_models(
        self,
        models: List[Tuple],  # List of (model, processor, name)
        test_data: List[Dict]
    ) -> Dict:
        """
        เปรียบเทียบหลายโมเดล
        
        Args:
            models: list ของ (model, processor, name) tuples
            test_data: test dataset
            
        Returns:
            Dictionary with comparison results
        """
        logger.info(f"Comparing {len(models)} models")
        
        results = {}
        
        for model, processor, name in models:
            self.set_model(model, processor)
            metrics = self.evaluate_model(test_data)
            results[name] = metrics
        
        logger.info("Model comparison complete")
        return results


if __name__ == "__main__":
    # ทดสอบ TestManager
    import sys
    sys.path.append('.')
    from src.utils import setup_logging
    
    setup_logging()
    
    print("Testing TestManager...")
    
    manager = TestManager()
    
    # ทดสอบ CER calculation
    print("\nTesting CER calculation:")
    cer1 = manager.calculate_cer("hello", "helo")
    print(f"  CER('hello', 'helo'): {cer1:.4f}")
    
    cer2 = manager.calculate_cer("test", "test")
    print(f"  CER('test', 'test'): {cer2:.4f}")
    
    # ทดสอบ WER calculation
    print("\nTesting WER calculation:")
    wer1 = manager.calculate_wer("hello world", "hello word")
    print(f"  WER('hello world', 'hello word'): {wer1:.4f}")
    
    print("\nTestManager test completed!")
